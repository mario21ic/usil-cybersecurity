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
5) Escanear un host del discovery
0) Salir
```

**Ctrl+C**:

- **Durante una opción** (un escaneo en curso, o mientras pide una IP): cancela esa opción y **vuelve al menú**. nmap también se detiene, y los archivos del escaneo cancelado pueden quedar incompletos.
  ```text
  [-] Cancelado por el usuario. Volviendo al menu...
  ```
- **En el menú** (`Opcion:`): sale del programa (igual que `0` o Ctrl+D).
  ```text
  [*] Interrumpido por el usuario. Saliendo...
  ```

| Opción | Qué hace | Comando nmap |
|---|---|---|
| **1) Host discovery** | Pide una subred, encuentra los hosts vivos (ping scan) con su **TTL, sistema operativo estimado, MAC y fabricante**, y los guarda en `resultados/host-discovery/hosts-<red>.txt` (ej. `resultados/host-discovery/hosts-192.168.2.0-24.txt`). Una IP terminada en `.0` se interpreta como `/24`. | `nmap -sn <red> -T4 --disable-arp-ping -oX -` |
| **2) Escanear hosts del discovery** | Eliges un discovery guardado y, para cada IP: busca **todos** los puertos abiertos y luego detecta versiones solo en esos puertos. | `nmap -Pn -sS -p- <ip> -T4 --open -oG -` → `nmap -Pn -sS -sV -T4 -v -p<puertos> <ip>` |
| **3) Ver hosts del discovery** | Eliges un discovery guardado y muestra sus IPs, TTL, SO, MAC y fabricante. | — |
| **4) Escanear una IP** | Detección de versiones directa sobre una IP, con **parámetros extra** opcionales. | `nmap -Pn -sS -sV -T4 -v <ip>` |
| **5) Escanear un host del discovery** | Eliges un discovery guardado y un host de la lista; lo escanea igual que la opción 2 (todos los puertos y luego versiones). | igual que la opción 2 |
| **0) Salir** | | |

### Host discovery: sistema operativo, MAC y fabricante

```text
[*] Hosts vivos en resultados/host-discovery/hosts-192.168.2.0-24.txt (3):
    1) 192.168.2.1      TTL 255  Cisco/Network  AA:BB:CC:DD:EE:01  TP-Link
    2) 192.168.2.11     TTL 128  Windows        AA:BB:CC:DD:EE:0B  Dell
    3) 192.168.2.20     TTL 64   Linux/Unix     -                  -
```

**Sistema operativo por TTL**: se estima a partir del TTL de la respuesta del host:

| TTL | SO |
|---|---|
| 0 (sin dato) | Unknown |
| 1 – 64 | Linux/Unix |
| 65 – 128 | Windows |
| 129 – 255 | Cisco/Network |

Es solo una estimación: cada router intermedio reduce el TTL en 1, y algunos equipos usan valores distintos. Para una detección más precisa usa `-O` en la opción 4.

El discovery usa `--disable-arp-ping`: en red local nmap haría ping por ARP, que no tiene TTL, y todos los hosts saldrían `Unknown`. Así se usan pings ICMP/TCP, que sí lo tienen.

**MAC y fabricante**: nmap solo los obtiene de hosts en la **misma red local** y ejecutando como root. Para hosts en otras redes, o para la propia máquina, se muestra `-`.

Cada red descubierta se guarda en su propio archivo (una línea por host: `IP<TAB>MAC<TAB>fabricante<TAB>TTL<TAB>SO`), así que puedes salir y usar las opciones 2, 3 o 5 en otra ejecución. Si hay un solo discovery guardado, estas opciones lo usan directamente; si hay varios, muestran la lista para elegir:

```text
  1) resultados/host-discovery/hosts-10.0.0.0-24.txt
  2) resultados/host-discovery/hosts-192.168.2.0-24.txt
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
> Los parámetros de salida `-oN`, `-oX`, `-oA` y `-oG` están **bloqueados**: el script ya define la salida. Si los usas, el escaneo no se ejecuta:
>
> ```text
> [-] No se permite -oN: el script ya guarda los resultados
> ```

## Resultados

Todo se guarda en `resultados/`, que está en `.gitignore` (no se sube al repositorio).

```text
resultados/
├── host-discovery/                                  # opciones 1, 2 y 5
│   ├── hosts-192.168.2.0-24.txt                     # hosts vivos de cada discovery (opción 1)
│   └── ip-192-168-2-11/
│       ├── puertosversion-20261206-085500.nmap      # salida normal de nmap
│       ├── puertosversion-20261206-085500.xml       # salida XML de nmap
│       └── puertosversion-20261206-085500.json      # resumen en JSON
└── single/                                          # opción 4
    └── ip-192-168-66-66/
        ├── puertosversion-20261206-090000.nmap
        ├── puertosversion-20261206-090000.xml
        └── puertosversion-20261206-090000.json
```

- Los escaneos de la **opción 4** (IP suelta) van a `resultados/single/`; los que vienen de un **host discovery** (opciones 2 y 5) van a `resultados/host-discovery/`. Así, escanear la misma IP por ambos caminos no mezcla los resultados.

- Cada escaneo crea archivos nuevos con **fecha y hora** (`AAAAMMDD-HHMMSS`), así se conserva el historial.
- Al terminar, las opciones 2, 4 y 5 muestran las rutas de los archivos generados.
- Al terminar cada escaneo se muestra el **SO estimado por TTL** y la **MAC con su fabricante** de cada host (`[*] 192.168.2.11 -> SO: Linux/Unix (TTL 64), MAC: 00:E0:4C:88:81:44 (Realtek Semiconductor)`), y quedan en los campos `ttl`, `so`, `mac` y `fabricante` del `.json`. El TTL se toma de la respuesta de los puertos; la MAC solo aparece para hosts de la misma red local (si no, `-`).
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
      "mac": "00:E0:4C:88:81:44",
      "fabricante": "Realtek Semiconductor",
      "ttl": 64,
      "so": "Linux/Unix",
      "puertos": [
        {"puerto": 22, "protocolo": "tcp", "estado": "open",
         "servicio": "ssh", "producto": "OpenSSH", "version": "8.9p1"}
      ]
    }
  ]
}
```

> Como el script corre con `sudo`, los archivos en `resultados/` quedan a nombre de root. Para editarlos sin `sudo`: `sudo chown -R $USER resultados`

## Tests

Tests unitarios con `unittest` (librería estándar). No ejecutan `nmap` ni necesitan root: las llamadas a nmap se simulan con `unittest.mock`, y cada test corre en una carpeta temporal.

```bash
python3 -m unittest -v
```

Cubren:

- `combinar`: reemplazo y agregado de parámetros extra
- `salidas_bloqueadas`: detección de `-oN/-oX/-oA/-oG` y bloqueo del escaneo en la opción 4
- `sistema_operativo` / `ttl_de_host`: SO según TTL (límites 64/128/255) y TTL tomado del status o de los puertos
- `mac_de_host`: MAC y fabricante de un host, o `-` si no hay
- `xml_a_json`: conversión del XML de nmap a JSON (comando, fecha, MAC, fabricante, TTL, SO, puertos, servicios)
- Host discovery: conversión `.0` → `/24`, `--disable-arp-ping`, parseo de IP/MAC/fabricante/TTL/SO, hosts caídos ignorados, nombre del archivo por red (`resultados/host-discovery/hosts-<red>.txt`), compatibilidad con archivos antiguos (solo IP) y selección entre varios discovery
- Escaneos: SO y MAC/fabricante mostrados al terminar, armado del comando, extracción de puertos abiertos, nombres de archivos de salida, opción 5 (host elegido y elección inválida)
- Menú: validación de root, opción inválida, Ctrl+C en el menú (sale) y Ctrl+C durante una opción (vuelve al menú)

## Estructura

```text
myscan/
├── main.py        # script principal (menú + escaneos)
├── test_main.py   # tests unitarios
├── AGENTS.md      # guía para agentes de IA (Claude Code, Codex, etc.)
├── todo.md        # features implementadas y pendientes
├── .gitignore     # ignora resultados/ y __pycache__/
└── README.md
```

## Flujo recomendado

1. `sudo python3 main.py`
2. Opción **1** → `192.168.2.0` (descubre los hosts vivos)
3. Opción **3** → revisa la lista
4. Opción **2** → escaneo completo de puertos y versiones de todos los hosts
5. Opción **5** → reescanea un host concreto del discovery
6. Opción **4** → profundiza en una IP concreta (`-sC`, `--script vuln`, `-O`, …)
7. Revisa `resultados/host-discovery/ip-*/` y `resultados/single/ip-*/`
