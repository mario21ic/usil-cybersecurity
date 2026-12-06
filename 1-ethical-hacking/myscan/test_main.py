"""Tests unitarios de main.py. Ejecutar: python3 -m unittest -v"""
import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import main

XML_EJEMPLO = """<?xml version="1.0"?>
<nmaprun args="nmap -Pn -sS -sV -T4 -v 192.168.2.11" startstr="Sun Dec  6 08:00:00 2026">
  <host>
    <status state="up" reason="user-set" reason_ttl="0"/>
    <address addr="192.168.2.11" addrtype="ipv4"/>
    <address addr="00:E0:4C:88:81:44" addrtype="mac" vendor="Realtek Semiconductor"/>
    <ports>
      <port protocol="tcp" portid="22">
        <state state="open" reason="syn-ack" reason_ttl="64"/>
        <service name="ssh" product="OpenSSH" version="8.9p1"/>
      </port>
      <port protocol="tcp" portid="8080">
        <state state="open"/>
      </port>
    </ports>
  </host>
</nmaprun>
"""

XML_DISCOVERY = """<?xml version="1.0"?>
<nmaprun args="nmap -sn 192.168.2.0/24 -T4 -oX -">
  <host>
    <status state="up" reason="echo-reply" reason_ttl="255"/>
    <address addr="192.168.2.1" addrtype="ipv4"/>
    <address addr="AA:BB:CC:DD:EE:01" addrtype="mac" vendor="TP-Link"/>
  </host>
  <host>
    <status state="up" reason="echo-reply" reason_ttl="128"/>
    <address addr="192.168.2.11" addrtype="ipv4"/>
  </host>
  <host>
    <status state="down"/>
    <address addr="192.168.2.50" addrtype="ipv4"/>
  </host>
</nmaprun>
"""

GREP_PUERTOS = (
    "Host: 192.168.2.11 ()\tPorts: 22/open/tcp//ssh///, 80/open/tcp//http///, "
    "445/open/tcp//microsoft-ds///\n"
)


class EnCarpetaTemporal(unittest.TestCase):
    """Cada test corre en una carpeta temporal para no ensuciar el proyecto."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.cwd = os.getcwd()
        os.chdir(self.tmp.name)

    def tearDown(self):
        os.chdir(self.cwd)
        self.tmp.cleanup()


class TestCombinar(unittest.TestCase):
    def test_sin_extras_usa_defaults(self):
        self.assertEqual(main.combinar([]), main.DEFAULTS)

    def test_timing_reemplaza_default(self):
        r = main.combinar(["-T2"])
        self.assertIn("-T2", r)
        self.assertNotIn("-T4", r)

    def test_verbose_reemplaza_default(self):
        r = main.combinar(["-vvv"])
        self.assertIn("-vvv", r)
        self.assertNotIn("-v", r)

    def test_tipo_scan_reemplaza_sS_pero_no_sV(self):
        r = main.combinar(["-sT"])
        self.assertIn("-sT", r)
        self.assertNotIn("-sS", r)
        self.assertIn("-sV", r)

    def test_parametros_nuevos_se_agregan(self):
        r = main.combinar(["-p-", "--script", "vuln"])
        self.assertEqual(r, main.DEFAULTS + ["-p-", "--script", "vuln"])


class TestSistemaOperativo(unittest.TestCase):
    def test_por_ttl(self):
        casos = {0: "Unknown", 1: "Linux/Unix", 64: "Linux/Unix", 63: "Linux/Unix",
                 65: "Windows", 128: "Windows", 127: "Windows", 129: "Cisco/Network",
                 255: "Cisco/Network"}
        for ttl, so in casos.items():
            with self.subTest(ttl=ttl):
                self.assertEqual(main.sistema_operativo(ttl), so)

    def test_mac_de_host_sin_mac(self):
        host = main.ET.fromstring('<host><address addr="10.0.0.1" addrtype="ipv4"/></host>')
        self.assertEqual(main.mac_de_host(host), ("-", "-"))

    def test_ttl_de_host_sin_ttl(self):
        host = main.ET.fromstring('<host><status state="up" reason_ttl="0"/></host>')
        self.assertEqual(main.ttl_de_host(host), 0)


class TestSalidasBloqueadas(unittest.TestCase):
    def test_detecta_salidas(self):
        extras = ["-p-", "-oN", "a.txt", "-oXb.xml", "-oA", "c", "-oG", "d"]
        self.assertEqual(main.salidas_bloqueadas(extras), ["-oN", "-oXb.xml", "-oA", "-oG"])

    def test_sin_salidas(self):
        self.assertEqual(main.salidas_bloqueadas(["-sT", "-O", "--open"]), [])


class TestXmlAJson(EnCarpetaTemporal):
    def test_convierte_xml(self):
        with open("r.xml", "w") as f:
            f.write(XML_EJEMPLO)
        main.xml_a_json("r.xml", "r.json")

        with open("r.json") as f:
            data = json.load(f)
        self.assertEqual(data["comando"], "nmap -Pn -sS -sV -T4 -v 192.168.2.11")
        self.assertEqual(data["fecha"], "Sun Dec  6 08:00:00 2026")
        self.assertEqual(data["hosts"][0]["ip"], "192.168.2.11")
        self.assertEqual(data["hosts"][0]["ttl"], 64)  # status con TTL 0 -> se usa el del puerto
        self.assertEqual(data["hosts"][0]["so"], "Linux/Unix")
        self.assertEqual(data["hosts"][0]["mac"], "00:E0:4C:88:81:44")
        self.assertEqual(data["hosts"][0]["fabricante"], "Realtek Semiconductor")
        ssh, web = data["hosts"][0]["puertos"]
        self.assertEqual(ssh, {"puerto": 22, "protocolo": "tcp", "estado": "open",
                               "servicio": "ssh", "producto": "OpenSSH", "version": "8.9p1"})
        self.assertEqual(web["servicio"], "")  # puerto sin <service>

    def test_conserva_xml(self):
        with open("r.xml", "w") as f:
            f.write(XML_EJEMPLO)
        main.xml_a_json("r.xml", "r.json")
        self.assertTrue(os.path.exists("r.xml"))

    def test_sin_xml_no_crea_json(self):
        main.xml_a_json("no-existe.xml", "r.json")
        self.assertFalse(os.path.exists("r.json"))


class TestHostDiscovery(EnCarpetaTemporal):
    @patch("builtins.input", return_value="192.168.2.0")
    @patch("main.ejecutar", return_value=XML_DISCOVERY)
    def test_guarda_hosts_vivos(self, ejecutar, _input):
        with redirect_stdout(io.StringIO()) as out:
            main.host_discovery()

        cmd = ejecutar.call_args.args[0]
        self.assertIn("192.168.2.0/24", cmd)  # .0 se convierte en /24
        self.assertIn("-sn", cmd)
        self.assertIn("--disable-arp-ping", cmd)
        self.assertEqual(main.leer_hosts("resultados/host-discovery/hosts-192.168.2.0-24.txt"), [
            {"ip": "192.168.2.1", "mac": "AA:BB:CC:DD:EE:01", "fabricante": "TP-Link",
             "ttl": 255, "so": "Cisco/Network"},
            {"ip": "192.168.2.11", "mac": "-", "fabricante": "-", "ttl": 128, "so": "Windows"},
        ])
        self.assertIn("TP-Link", out.getvalue())
        self.assertIn("Windows", out.getvalue())

    def test_parsear_discovery_ignora_hosts_caidos(self):
        ips = [h["ip"] for h in main.parsear_discovery(XML_DISCOVERY)]
        self.assertEqual(ips, ["192.168.2.1", "192.168.2.11"])

    def test_parsear_discovery_salida_vacia(self):
        self.assertEqual(main.parsear_discovery(""), [])

    def test_leer_hosts_formato_antiguo_solo_ip(self):
        os.makedirs("resultados/host-discovery")
        with open("resultados/host-discovery/hosts-x.txt", "w") as f:
            f.write("10.0.0.1\n\n")
        self.assertEqual(main.leer_hosts("resultados/host-discovery/hosts-x.txt"),
                         [{"ip": "10.0.0.1", "mac": "-", "fabricante": "-", "ttl": 0, "so": "Unknown"}])

    def test_archivo_hosts_por_red(self):
        self.assertEqual(main.archivo_hosts("192.168.2.0/24"), "resultados/host-discovery/hosts-192.168.2.0-24.txt")
        self.assertEqual(main.archivo_hosts("10.0.0.5"), "resultados/host-discovery/hosts-10.0.0.5.txt")

    def test_leer_hosts_sin_archivo(self):
        self.assertEqual(main.leer_hosts("resultados/no-existe.txt"), [])
        self.assertEqual(main.leer_hosts(None), [])


class TestElegirArchivoHosts(EnCarpetaTemporal):
    def crear(self, *nombres):
        os.makedirs("resultados/host-discovery", exist_ok=True)
        for n in nombres:
            with open(f"resultados/host-discovery/{n}", "w") as f:
                f.write("10.0.0.1\n")

    def test_sin_archivos(self):
        with redirect_stdout(io.StringIO()) as out:
            self.assertIsNone(main.elegir_archivo_hosts())
        self.assertIn("Primero ejecuta la opcion 1", out.getvalue())

    def test_un_archivo_se_usa_directo(self):
        self.crear("hosts-10.0.0.0-24.txt")
        self.assertEqual(main.elegir_archivo_hosts(), "resultados/host-discovery/hosts-10.0.0.0-24.txt")

    @patch("builtins.input", return_value="2")
    def test_varios_archivos_se_elige(self, _input):
        self.crear("hosts-10.0.0.0-24.txt", "hosts-192.168.2.0-24.txt")
        with redirect_stdout(io.StringIO()):
            self.assertEqual(main.elegir_archivo_hosts(), "resultados/host-discovery/hosts-192.168.2.0-24.txt")

    @patch("builtins.input", return_value="5")
    def test_eleccion_invalida(self, _input):
        self.crear("hosts-10.0.0.0-24.txt", "hosts-192.168.2.0-24.txt")
        with redirect_stdout(io.StringIO()):
            self.assertIsNone(main.elegir_archivo_hosts())


class TestEscaneos(EnCarpetaTemporal):
    @patch("main.ejecutar")
    def test_escanear_versiones_muestra_so(self, ejecutar):
        def nmap_falso(cmd):  # simula nmap escribiendo el XML en la ruta de -oX
            with open(cmd[cmd.index("-oX") + 1], "w") as f:
                f.write(XML_EJEMPLO)
        ejecutar.side_effect = nmap_falso
        with redirect_stdout(io.StringIO()) as out:
            main.escanear_versiones("192.168.2.11")
        self.assertIn("192.168.2.11 -> SO: Linux/Unix (TTL 64), MAC: 00:E0:4C:88:81:44 "
                      "(Realtek Semiconductor)", out.getvalue())

    @patch("main.ejecutar")
    def test_escanear_versiones_arma_comando_y_archivos(self, ejecutar):
        archivos = main.escanear_versiones("192.168.2.11", ["22", "80"], ["-T2"])

        cmd = ejecutar.call_args.args[0]
        self.assertEqual(cmd[0], "nmap")
        self.assertIn("-p22,80", cmd)
        self.assertIn("-T2", cmd)
        self.assertNotIn("-T4", cmd)
        self.assertTrue(os.path.isdir("resultados/host-discovery/ip-192-168-2-11"))  # destino por defecto
        self.assertEqual([os.path.splitext(a)[1] for a in archivos], [".nmap", ".xml", ".json"])
        self.assertTrue(all("puertosversion-" in a for a in archivos))

    @patch("main.escanear_versiones", return_value=["a.nmap"])
    @patch("main.ejecutar", return_value=GREP_PUERTOS)
    def test_host_discovery_extrae_puertos(self, _ejecutar, versiones):
        with redirect_stdout(io.StringIO()):
            main.escanear_host_discovery("192.168.2.11")
        versiones.assert_called_once_with("192.168.2.11", ["22", "80", "445"])

    @patch("main.escanear_versiones")
    @patch("main.ejecutar", return_value="")
    def test_sin_puertos_abiertos_no_escanea_versiones(self, _ejecutar, versiones):
        with redirect_stdout(io.StringIO()):
            self.assertEqual(main.escanear_host_discovery("192.168.2.11"), [])
        versiones.assert_not_called()

    @patch("main.escanear_host_discovery", return_value=["x.nmap"])
    def test_rango_usa_hosts_guardados(self, escanear):
        os.makedirs("resultados/host-discovery")
        with open("resultados/host-discovery/hosts-10.0.0.0-24.txt", "w") as f:
            f.write("10.0.0.1\n10.0.0.2\n")
        with redirect_stdout(io.StringIO()):
            main.escanear_rango()
        self.assertEqual([c.args[0] for c in escanear.call_args_list], ["10.0.0.1", "10.0.0.2"])

    @patch("builtins.input", side_effect=["192.168.66.66", "-sT -p-"])
    @patch("main.escanear_versiones", return_value=[])
    def test_opcion4_pasa_parametros_extra(self, versiones, _input):
        with redirect_stdout(io.StringIO()):
            main.escanear_ip()
        versiones.assert_called_once_with("192.168.66.66", extras=["-sT", "-p-"],
                                          destino="resultados/single")

    @patch("main.ejecutar")
    def test_opcion4_y_discovery_no_se_mezclan(self, _ejecutar):
        single = main.escanear_versiones("192.168.66.66", destino=main.DIR_SINGLE)
        discovery = main.escanear_versiones("192.168.66.66", ["22"])
        self.assertTrue(all(a.startswith("resultados/single/ip-192-168-66-66/") for a in single))
        self.assertTrue(all(a.startswith("resultados/host-discovery/ip-192-168-66-66/") for a in discovery))

    @patch("builtins.input", side_effect=["192.168.66.66", "-p- -oN salida.txt"])
    @patch("main.escanear_versiones")
    def test_opcion4_bloquea_salidas(self, versiones, _input):
        with redirect_stdout(io.StringIO()) as out:
            main.escanear_ip()
        versiones.assert_not_called()
        self.assertIn("No se permite -oN", out.getvalue())

    @patch("builtins.input", return_value="2")
    @patch("main.escanear_host_discovery", return_value=["x.nmap"])
    def test_opcion5_escanea_host_elegido(self, escanear, _input):
        os.makedirs("resultados/host-discovery")
        with open("resultados/host-discovery/hosts-10.0.0.0-24.txt", "w") as f:
            f.write("10.0.0.1\t-\t-\t64\tLinux/Unix\n10.0.0.2\tAA:BB:CC:DD:EE:02\tDell\t128\tWindows\n")
        with redirect_stdout(io.StringIO()) as out:
            main.escanear_un_host()
        escanear.assert_called_once_with("10.0.0.2")
        self.assertIn("x.nmap", out.getvalue())

    @patch("builtins.input", return_value="9")
    @patch("main.escanear_host_discovery")
    def test_opcion5_eleccion_invalida(self, escanear, _input):
        os.makedirs("resultados/host-discovery")
        with open("resultados/host-discovery/hosts-10.0.0.0-24.txt", "w") as f:
            f.write("10.0.0.1\n")
        with redirect_stdout(io.StringIO()):
            main.escanear_un_host()
        escanear.assert_not_called()


class TestMain(EnCarpetaTemporal):
    @patch("os.geteuid", return_value=1000)
    def test_sin_root_sale(self, _uid):
        with redirect_stdout(io.StringIO()) as out, self.assertRaises(SystemExit):
            main.main()
        self.assertIn("necesita root", out.getvalue())

    @patch("builtins.input", side_effect=KeyboardInterrupt)
    @patch("os.geteuid", return_value=0)
    def test_ctrl_c_sale_limpio(self, _uid, _input):
        with redirect_stdout(io.StringIO()) as out, self.assertRaises(SystemExit) as salida:
            main.main()
        self.assertEqual(salida.exception.code, 0)
        self.assertIn("Saliendo", out.getvalue())

    @patch("builtins.input", side_effect=["1", "0"])
    @patch("main.host_discovery", side_effect=KeyboardInterrupt)
    @patch("os.geteuid", return_value=0)
    def test_ctrl_c_en_escaneo_vuelve_al_menu(self, _uid, discovery, _input):
        with redirect_stdout(io.StringIO()) as out:
            main.main()  # no lanza SystemExit: vuelve al menu y luego sale con "0"
        discovery.assert_called_once()
        self.assertIn("Volviendo al menu", out.getvalue())
        self.assertEqual(out.getvalue().count("=== MENU ==="), 2)

    @patch("builtins.input", side_effect=["9", "0"])
    @patch("os.geteuid", return_value=0)
    def test_opcion_invalida_y_salir(self, _uid, _input):
        with redirect_stdout(io.StringIO()) as out:
            main.main()
        self.assertIn("Opcion invalida", out.getvalue())


if __name__ == "__main__":
    unittest.main()
