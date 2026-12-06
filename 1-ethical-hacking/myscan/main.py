import glob
import json
import os
import re
import shlex
from datetime import datetime
import subprocess
import sys
import xml.etree.ElementTree as ET

DIR_DISCOVERY = "resultados/host-discovery"  # opcion 1 (hosts) y resultados de opciones 2 y 5
DIR_SINGLE = "resultados/single"             # resultados de la opcion 4



def ejecutar(cmd, capturar=False):
    print("[+] Ejecutando:", " ".join(cmd))
    r = subprocess.run(cmd, capture_output=capturar, text=True)
    return r.stdout


def host_discovery():
    """Opcion 1: encuentra los hosts vivos de una subred."""
    red = input("Subred (ej: 192.168.2.0/24): ").strip()
    if red.endswith(".0"):
        red += "/24"
    # --disable-arp-ping: en red local nmap usa ARP (TTL 0); asi obtenemos el TTL real
    salida = ejecutar(["nmap", "-sn", red, "-T4", "--disable-arp-ping", "-oX", "-"], capturar=True)
    hosts = parsear_discovery(salida)

    archivo = archivo_hosts(red)
    os.makedirs(DIR_DISCOVERY, exist_ok=True)
    with open(archivo, "w") as f:
        for h in hosts:
            f.write(f"{h['ip']}\t{h['mac']}\t{h['fabricante']}\t{h['ttl']}\t{h['so']}\n")
    print(f"[*] {len(hosts)} hosts guardados en {archivo}")
    ver_hosts(archivo)


def sistema_operativo(ttl):
    """Estima el SO por el TTL de la respuesta (los routers intermedios lo reducen)."""
    if ttl <= 0:
        return "Unknown"
    if ttl <= 64:
        return "Linux/Unix"
    if ttl <= 128:
        return "Windows"
    return "Cisco/Network"


def ttl_de_host(host):
    """TTL de un <host> del XML: el del status o, si es 0, el primer puerto con TTL."""
    for estado in [host.find("status")] + host.findall("ports/port/state"):
        if estado is not None and int(estado.get("reason_ttl", 0)) > 0:
            return int(estado.get("reason_ttl"))
    return 0


def mac_de_host(host):
    """MAC y fabricante de un <host> del XML ("-" si nmap no los obtuvo: otra red o la propia maquina)."""
    for addr in host.iter("address"):
        if addr.get("addrtype") == "mac":
            return addr.get("addr"), addr.get("vendor", "-")
    return "-", "-"


def parsear_discovery(xml):
    """Extrae IP, MAC, fabricante, TTL y SO de los hosts vivos del XML de nmap -sn.
    La MAC solo aparece en redes locales."""
    hosts = []
    if not xml.strip():  # nmap fallo o no devolvio nada
        return hosts
    for host in ET.fromstring(xml).iter("host"):
        if host.find("status").get("state") != "up":
            continue
        ttl = ttl_de_host(host)
        mac, fabricante = mac_de_host(host)
        hosts.append({"ip": host.find("address[@addrtype='ipv4']").get("addr"), "mac": mac,
                      "fabricante": fabricante, "ttl": ttl, "so": sistema_operativo(ttl)})
    return hosts


def archivo_hosts(red):
    """192.168.2.0/24 -> resultados/host-discovery/hosts-192.168.2.0-24.txt"""
    return f"{DIR_DISCOVERY}/hosts-{red.replace('/', '-')}.txt"


def elegir_archivo_hosts():
    """Lista los discovery guardados y deja elegir uno (si hay uno solo, lo usa)."""
    archivos = sorted(glob.glob(f"{DIR_DISCOVERY}/hosts-*.txt"))
    if not archivos:
        print("[-] No hay hosts. Primero ejecuta la opcion 1 (Host discovery)")
        return None
    if len(archivos) == 1:
        return archivos[0]
    for i, archivo in enumerate(archivos, 1):
        print(f"  {i}) {archivo}")
    eleccion = input("Elige un discovery: ").strip()
    if not eleccion.isdigit() or not 1 <= int(eleccion) <= len(archivos):
        print("[-] Opcion invalida")
        return None
    return archivos[int(eleccion) - 1]


def leer_hosts(archivo):
    """Devuelve [{"ip", "mac", "fabricante", "ttl", "so"}] de un archivo de discovery."""
    if not archivo or not os.path.exists(archivo):
        return []
    hosts = []
    with open(archivo) as f:
        for linea in f:
            partes = linea.rstrip("\n").split("\t")
            partes += ["-", "-", "0", "Unknown"][len(partes) - 1:]  # archivos antiguos con menos columnas
            if partes[0].strip():
                hosts.append({"ip": partes[0].strip(), "mac": partes[1], "fabricante": partes[2],
                              "ttl": int(partes[3]), "so": partes[4]})
    return hosts


def mostrar_hosts(hosts):
    for i, h in enumerate(hosts, 1):
        print(f"  {i:>3}) {h['ip']:<16} TTL {h['ttl']:<4} {h['so']:<14} {h['mac']:<18} {h['fabricante']}")


def ver_hosts(archivo=None):
    """Opcion 3: muestra los hosts guardados de un discovery."""
    archivo = archivo or elegir_archivo_hosts()
    hosts = leer_hosts(archivo)
    if not hosts:
        if archivo:
            print(f"[-] {archivo} no tiene hosts")
        return
    print(f"[*] Hosts vivos en {archivo} ({len(hosts)}):")
    mostrar_hosts(hosts)


SALIDAS_BLOQUEADAS = ("-oN", "-oX", "-oA", "-oG")
DEFAULTS = ["-Pn", "-sS", "-sV", "-T4", "-v"]
TIPOS_SCAN = {"-sS", "-sT", "-sA", "-sW", "-sM", "-sN", "-sF", "-sX"}


def clave(param):
    """Agrupa parametros que se pisan entre si: -T4/-T2, -v/-vv, -sS/-sT."""
    if param in TIPOS_SCAN:
        return "tipo-scan"
    if param.startswith("-T") or param.startswith("-v"):
        return param[:2]
    return param


def salidas_bloqueadas(extras):
    """Devuelve los parametros de salida (-oN/-oX/-oA/-oG) que el usuario intento usar."""
    return [e for e in extras if e.startswith(SALIDAS_BLOQUEADAS)]


def combinar(extras):
    """Los parametros extra reemplazan al default del mismo grupo; el resto se agrega."""
    claves = {clave(e) for e in extras}
    return [d for d in DEFAULTS if clave(d) not in claves] + extras


def escanear_versiones(ip, puertos=None, extras=(), destino=DIR_DISCOVERY):
    """Ejecuta nmap -sV sobre una IP (con o sin lista de puertos) y guarda el resultado en destino."""
    carpeta = f"{destino}/ip-{ip.replace('.', '-')}"
    os.makedirs(carpeta, exist_ok=True)
    fecha = datetime.now().strftime("%Y%m%d-%H%M%S")
    base = f"{carpeta}/puertosversion-{fecha}"

    cmd = ["nmap"] + combinar(list(extras))
    if puertos:
        cmd.append("-p" + ",".join(puertos))
    cmd += [ip, "-oN", f"{base}.nmap", "-oX", f"{base}.xml"]
    ejecutar(cmd)
    resultado = xml_a_json(f"{base}.xml", f"{base}.json")
    for h in resultado["hosts"] if resultado else []:
        print(f"[*] {h['ip']} -> SO: {h['so']} (TTL {h['ttl']}), MAC: {h['mac']} ({h['fabricante']})")
    return [f"{base}.nmap", f"{base}.xml", f"{base}.json"]


def xml_a_json(archivo_xml, archivo_json):
    """nmap no exporta JSON, asi que lo generamos a partir de su XML. Devuelve el resultado."""
    if not os.path.exists(archivo_xml):
        return None
    raiz = ET.parse(archivo_xml).getroot()
    resultado = {"comando": raiz.get("args"), "fecha": raiz.get("startstr"), "hosts": []}
    for host in raiz.iter("host"):
        puertos = []
        for p in host.iter("port"):
            servicio = p.find("service")
            s = servicio.attrib if servicio is not None else {}
            puertos.append({
                "puerto": int(p.get("portid")),
                "protocolo": p.get("protocol"),
                "estado": p.find("state").get("state"),
                "servicio": s.get("name", ""),
                "producto": s.get("product", ""),
                "version": s.get("version", ""),
            })
        ttl = ttl_de_host(host)
        mac, fabricante = mac_de_host(host)
        resultado["hosts"].append({"ip": host.find("address[@addrtype='ipv4']").get("addr"),
                                   "mac": mac, "fabricante": fabricante, "ttl": ttl,
                                   "so": sistema_operativo(ttl), "puertos": puertos})

    with open(archivo_json, "w") as f:
        json.dump(resultado, f, indent=2)
    return resultado


def escanear_ip():
    """Opcion 4: escaneo de versiones de una IP, con parametros extra opcionales."""
    ip = input("IP: ").strip()
    print(f"Comando por defecto: nmap {' '.join(DEFAULTS)} {ip}")
    print("Puedes agregar parametros o reemplazar los default (Enter = sin cambios).")
    print(f"  Ejemplo: -sT -T2 -p- --script vuln")
    print(f"  Resulta: nmap {' '.join(combinar(['-sT', '-T2', '-p-', '--script', 'vuln']))} {ip}")
    extras = shlex.split(input("Parametros extra: "))
    bloqueados = salidas_bloqueadas(extras)
    if bloqueados:
        print(f"[-] No se permite {' '.join(bloqueados)}: el script ya guarda los resultados")
        return
    mostrar_archivos(escanear_versiones(ip, extras=extras, destino=DIR_SINGLE))


def escanear_host_discovery(ip):
    """Busca todos los puertos abiertos de una IP y luego sus versiones."""
    salida = ejecutar(["nmap", "-Pn", "-sS", "-p-", ip, "-T4", "--open", "-oG", "-"],
                      capturar=True)
    puertos = re.findall(r"(\d+)/open/", salida)
    if not puertos:
        print(f"[-] {ip} no tiene puertos abiertos")
        return []
    print(f"[*] {ip} -> {','.join(puertos)}")
    return escanear_versiones(ip, puertos)


def escanear_rango():
    """Opcion 2: escanea los hosts guardados de un host discovery."""
    archivo = elegir_archivo_hosts()
    hosts = leer_hosts(archivo)
    if not hosts:
        if archivo:
            print(f"[-] {archivo} no tiene hosts")
        return
    archivos = []
    for h in hosts:
        archivos += escanear_host_discovery(h["ip"])
    mostrar_archivos(archivos)


def escanear_un_host():
    """Opcion 5: elige un host de un discovery y lo escanea como la opcion 2."""
    archivo = elegir_archivo_hosts()
    hosts = leer_hosts(archivo)
    if not hosts:
        if archivo:
            print(f"[-] {archivo} no tiene hosts")
        return
    mostrar_hosts(hosts)
    eleccion = input("Elige un host: ").strip()
    if not eleccion.isdigit() or not 1 <= int(eleccion) <= len(hosts):
        print("[-] Opcion invalida")
        return
    mostrar_archivos(escanear_host_discovery(hosts[int(eleccion) - 1]["ip"]))


def mostrar_archivos(archivos):
    print("\n[*] Resultados guardados en:")
    for archivo in archivos:
        print("   ", archivo)


def main():
    if os.geteuid() != 0:
        print("[-] Este script necesita root. Ejecuta: sudo python3 main.py")
        sys.exit(1)
    try:
        menu()
    except (KeyboardInterrupt, EOFError):
        print("\n[*] Interrumpido por el usuario. Saliendo...")
        sys.exit(0)


def menu():
    while True:
        print("\n=== MENU ===")
        print("1) Host discovery")
        print("2) Escanear hosts del discovery")
        print("3) Ver hosts del discovery")
        print("4) Escanear una IP")
        print("5) Escanear un host del discovery")
        print("0) Salir")
        opcion = input("Opcion: ").strip()  # Ctrl+C aqui sale del programa (lo captura main)

        if opcion == "0":
            break
        try:
            if opcion == "1":
                host_discovery()
            elif opcion == "2":
                escanear_rango()
            elif opcion == "3":
                ver_hosts()
            elif opcion == "4":
                escanear_ip()
            elif opcion == "5":
                escanear_un_host()
            else:
                print("[-] Opcion invalida")
        except KeyboardInterrupt:  # Ctrl+C durante una opcion: se cancela y vuelve al menu
            print("\n[-] Cancelado por el usuario. Volviendo al menu...")


if __name__ == "__main__":
    main()
