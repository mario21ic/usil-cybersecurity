import glob
import json
import os
import re
import shlex
from datetime import datetime
import subprocess
import sys
import xml.etree.ElementTree as ET



def ejecutar(cmd, capturar=False):
    print("[+] Ejecutando:", " ".join(cmd))
    r = subprocess.run(cmd, capture_output=capturar, text=True)
    return r.stdout


def host_discovery():
    """Opcion 1: encuentra los hosts vivos de una subred."""
    red = input("Subred (ej: 192.168.2.0/24): ").strip()
    if red.endswith(".0"):
        red += "/24"
    salida = ejecutar(["nmap", "-sn", red, "-T4", "-oG", "-"], capturar=True)

    hosts = [l.split()[1] for l in salida.splitlines() if "Status: Up" in l]

    archivo = archivo_hosts(red)
    os.makedirs("basic", exist_ok=True)
    with open(archivo, "w") as f:
        f.write("\n".join(hosts) + "\n")
    print(f"[*] {len(hosts)} hosts guardados en {archivo}")
    ver_hosts(archivo)


def archivo_hosts(red):
    """192.168.2.0/24 -> basic/hosts-192.168.2.0-24.txt"""
    return f"basic/hosts-{red.replace('/', '-')}.txt"


def elegir_archivo_hosts():
    """Lista los discovery guardados y deja elegir uno (si hay uno solo, lo usa)."""
    archivos = sorted(glob.glob("basic/hosts-*.txt"))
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
    if not archivo or not os.path.exists(archivo):
        return []
    with open(archivo) as f:
        return [l.strip() for l in f if l.strip()]


def ver_hosts(archivo=None):
    """Opcion 3: muestra los hosts guardados de un discovery."""
    archivo = archivo or elegir_archivo_hosts()
    hosts = leer_hosts(archivo)
    if not hosts:
        if archivo:
            print(f"[-] {archivo} no tiene hosts")
        return
    print(f"[*] Hosts vivos en {archivo} ({len(hosts)}):")
    for ip in hosts:
        print("   ", ip)


DEFAULTS = ["-Pn", "-sS", "-sV", "-T4", "-v"]
TIPOS_SCAN = {"-sS", "-sT", "-sA", "-sW", "-sM", "-sN", "-sF", "-sX"}


def clave(param):
    """Agrupa parametros que se pisan entre si: -T4/-T2, -v/-vv, -sS/-sT."""
    if param in TIPOS_SCAN:
        return "tipo-scan"
    if param.startswith("-T") or param.startswith("-v"):
        return param[:2]
    return param


def combinar(extras):
    """Los parametros extra reemplazan al default del mismo grupo; el resto se agrega."""
    claves = {clave(e) for e in extras}
    return [d for d in DEFAULTS if clave(d) not in claves] + extras


def escanear_versiones(ip, puertos=None, extras=()):
    """Ejecuta nmap -sV sobre una IP (con o sin lista de puertos) y guarda el resultado."""
    carpeta = f"basic/nmap/ip-{ip.replace('.', '-')}"
    os.makedirs(carpeta, exist_ok=True)
    fecha = datetime.now().strftime("%Y%m%d-%H%M%S")
    base = f"{carpeta}/puertosversion-{fecha}"

    cmd = ["nmap"] + combinar(list(extras))
    if puertos:
        cmd.append("-p" + ",".join(puertos))
    cmd += [ip, "-oN", f"{base}.nmap", "-oX", f"{base}.xml"]
    ejecutar(cmd)
    xml_a_json(f"{base}.xml", f"{base}.json")
    return [f"{base}.nmap", f"{base}.xml", f"{base}.json"]


def xml_a_json(archivo_xml, archivo_json):
    """nmap no exporta JSON, asi que lo generamos a partir de su XML."""
    if not os.path.exists(archivo_xml):
        return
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
        resultado["hosts"].append({"ip": host.find("address").get("addr"), "puertos": puertos})

    with open(archivo_json, "w") as f:
        json.dump(resultado, f, indent=2)


def escanear_ip():
    """Opcion 4: escaneo de versiones de una IP, con parametros extra opcionales."""
    ip = input("IP: ").strip()
    print(f"Comando por defecto: nmap {' '.join(DEFAULTS)} {ip}")
    print("Puedes agregar parametros o reemplazar los default (Enter = sin cambios).")
    print(f"  Ejemplo: -sT -T2 -p- --script vuln")
    print(f"  Resulta: nmap {' '.join(combinar(['-sT', '-T2', '-p-', '--script', 'vuln']))} {ip}")
    extras = shlex.split(input("Parametros extra: "))
    archivos = escanear_versiones(ip, extras=extras)
    print("\n[*] Resultados guardados en:")
    for archivo in archivos:
        print("   ", archivo)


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
    for ip in hosts:
        archivos += escanear_host_discovery(ip)

    print("\n[*] Resultados guardados en:")
    for archivo in archivos:
        print("   ", archivo)


def main():
    if os.geteuid() != 0:
        print("[-] Este script necesita root. Ejecuta: sudo python3 main.py")
        sys.exit(1)

    while True:
        print("\n=== MENU ===")
        print("1) Host discovery")
        print("2) Escanear hosts del discovery")
        print("3) Ver hosts del discovery")
        print("4) Escanear una IP")
        print("0) Salir")
        opcion = input("Opcion: ").strip()

        if opcion == "1":
            host_discovery()
        elif opcion == "2":
            escanear_rango()
        elif opcion == "3":
            ver_hosts()
        elif opcion == "4":
            escanear_ip()
        elif opcion == "0":
            break
        else:
            print("[-] Opcion invalida")


if __name__ == "__main__":
    main()
