# myscan

Automatizador de reconocimiento con `nmap` escrito en Python. Hecho con fines **educativos** para el curso de Ethical Hacking (USIL), módulo de reconocimiento.

Reemplaza el flujo manual de:

```bash
nmap -Pn -sS -p- 192.168.2.0/24 -T4 -vvv                     # 1. descubrir hosts y puertos
nmap -Pn -sS -sV -p22,80,... 192.168.2.11 -T4 -v -oA ...     # 2. versiones, host por host
```

por un menú interactivo que descubre los hosts, encuentra sus puertos abiertos, detecta versiones y guarda todo en disco.

> ⚠️ **Aviso legal:** escanea únicamente redes y equipos que te pertenezcan o para los que tengas autorización explícita. El escaneo no autorizado puede ser ilegal.

## Requisitos

- Python **3.8+** (solo librería estándar, sin dependencias)
- [`nmap`](https://nmap.org/) instalado y en el `PATH`
- Privilegios de **root / sudo**: el escaneo `-sS` (SYN) usa sockets raw

```bash
# macOS
brew install nmap
# Debian / Ubuntu / Kali
sudo apt install nmap
```

## Uso

```bash
sudo python3 main.py
```

Si no se ejecuta como root, el script termina con:

```text
[-] Este script necesita root. Ejecuta: sudo python3 main.py
```

### Menú

```text
=== MENU ===
1) Host discovery
2) Escanear hosts del discovery
3) Ver hosts del discovery
4) Escanear una IP
0) Salir
```

| Opción | Qué hace | Comando nmap |
|---|---|---|
| **1) Host discovery** | Pide una subred, encuentra los hosts vivos (ping scan) y los guarda en `basic/hosts-<red>.txt` (ej. `basic/hosts-192.168.2.0-24.txt`). Una IP terminada en `.0` se interpreta como `/24`. | `nmap -sn <red> -T4 -oG -` |
| **2) Escanear hosts del discovery** | Eliges un discovery guardado y, para cada IP: busca **todos** los puertos abiertos y luego detecta versiones solo en esos puertos. | `nmap -Pn -sS -p- <ip> -T4 --open -oG -` → `nmap -Pn -sS -sV -T4 -v -p<puertos> <ip>` |
| **3) Ver hosts del discovery** | Eliges un discovery guardado y muestra sus IPs. | — |
| **4) Escanear una IP** | Detección de versiones directa sobre una IP, con **parámetros extra** opcionales. | `nmap -Pn -sS -sV -T4 -v <ip>` |
| **0) Salir** | | |

Cada red descubierta se guarda en su propio archivo, así que puedes salir y usar la opción 2 o 3 en otra ejecución. Si hay un solo discovery guardado, las opciones 2 y 3 lo usan directamente; si hay varios, muestran la lista para elegir:

```text
  1) basic/hosts-10.0.0.0-24.txt
  2) basic/hosts-192.168.2.0-24.txt
Elige un discovery: 2
```

### Opción 4: parámetros extra

Después de la IP, el script muestra el comando por defecto y un ejemplo:

```text
IP: 192.168.66.66
Comando por defecto: nmap -Pn -sS -sV -T4 -v 192.168.66.66
Puedes agregar parametros o reemplazar los default (Enter = sin cambios).
  Ejemplo: -sT -T2 -p- --script vuln
  Resulta: nmap -Pn -sV -v -sT -T2 -p- --script vuln 192.168.66.66
Parametros extra:
```

Reglas de reemplazo:

| Escribes | Reemplaza al default |
|---|---|
| `-T0` … `-T5` | `-T4` |
| `-vv`, `-vvv` | `-v` |
| `-sT`, `-sA`, `-sN`, `-sF`, `-sX`, `-sW`, `-sM` | `-sS` |
| cualquier otro (`-p-`, `-p22,80`, `-O`, `-sC`, `--script vuln`…) | se agrega |

Ejemplos:

| Parámetros extra | Comando resultante |
|---|---|
| *(Enter)* | `nmap -Pn -sS -sV -T4 -v <ip>` |
| `-p-` | `nmap -Pn -sS -sV -T4 -v -p- <ip>` |
| `-T2 -vvv` | `nmap -Pn -sS -sV -T2 -vvv <ip>` |
| `-sT -p22,80 -sC` | `nmap -Pn -sV -T4 -v -sT -p22,80 -sC <ip>` |

> Sin `-p`, nmap revisa solo los **1000 puertos más comunes**. Usa `-p-` o la opción 2 para revisar los 65535.
>
> No agregues `-oN`, `-oX` ni `-oA`: el script ya define la salida.

## Resultados

```text
basic/
├── hosts-192.168.2.0-24.txt                     # hosts vivos de cada discovery (opción 1)
└── nmap/
    └── ip-192-168-2-11/
        ├── puertosversion-20261206-085500.nmap # salida normal de nmap
        ├── puertosversion-20261206-085500.xml  # salida XML de nmap
        └── puertosversion-20261206-085500.json # resumen en JSON
```

- Cada escaneo crea archivos nuevos con **fecha y hora** (`AAAAMMDD-HHMMSS`), así se conserva el historial.
- Al terminar, las opciones 2 y 4 muestran las rutas de los archivos generados.
- El **comando usado** queda registrado en la primera línea del `.nmap` y en el campo `comando` del `.json`.
- El `.xml` puede importarse en otras herramientas (por ejemplo Metasploit con `db_import`, o `xsltproc` para un reporte HTML).

Ejemplo de `.json`:

```json
{
  "comando": "nmap -Pn -sS -sV -T4 -v -p22,80 -oN ....nmap -oX ....xml 192.168.2.11",
  "fecha": "Sun Dec  6 08:55:00 2026",
  "hosts": [
    {
      "ip": "192.168.2.11",
      "puertos": [
        {"puerto": 22, "protocolo": "tcp", "estado": "open",
         "servicio": "ssh", "producto": "OpenSSH", "version": "8.9p1"}
      ]
    }
  ]
}
```

> Como el script corre con `sudo`, los archivos en `basic/` quedan a nombre de root. Para editarlos sin `sudo`: `sudo chown -R $USER basic`

## Tests

Tests unitarios con `unittest` (librería estándar). No ejecutan `nmap` ni necesitan root: las llamadas a nmap se simulan con `unittest.mock`, y cada test corre en una carpeta temporal.

```bash
python3 -m unittest -v
```

Cubren:

- `combinar`: reemplazo y agregado de parámetros extra
- `xml_a_json`: conversión del XML de nmap a JSON (comando, fecha, puertos, servicios)
- Host discovery: conversión `.0` → `/24`, parseo de hosts vivos, nombre del archivo por red (`basic/hosts-<red>.txt`) y selección entre varios discovery
- Escaneos: armado del comando, extracción de puertos abiertos, nombres de archivos de salida
- Menú: validación de root y opción inválida

## Estructura

```text
myscan/
├── main.py        # script principal (menú + escaneos)
├── test_main.py   # tests unitarios
├── AGENTS.md      # guía para agentes de IA (Claude Code, Codex, etc.)
├── todo.md        # features implementadas y pendientes
└── README.md
```

## Flujo recomendado

1. `sudo python3 main.py`
2. Opción **1** → `192.168.2.0` (descubre los hosts vivos)
3. Opción **3** → revisa la lista
4. Opción **2** → escaneo completo de puertos y versiones de todos los hosts
5. Opción **4** → profundiza en una IP concreta (`-sC`, `--script vuln`, `-O`, …)
6. Revisa `basic/nmap/ip-*/`
