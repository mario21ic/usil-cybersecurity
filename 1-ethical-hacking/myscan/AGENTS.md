# AGENTS.md

Guía para agentes de IA (Claude Code, Codex, etc.) que trabajen en este repositorio.

## ⚠️ Regla obligatoria: README y tests en cada cambio

**En cada ejecución que modifique el código, antes de terminar:**

1. **Actualiza `README.md`** si cambió algo visible para el usuario: opciones del menú, comandos nmap, parámetros, rutas o formatos de los archivos de resultados, requisitos, ejemplos de salida.
2. **Actualiza `test_main.py`**: agrega tests para la lógica nueva, ajusta los que cambien de comportamiento y elimina los que ya no apliquen. Actualiza también la sección "Tests" del README (qué cubren).
3. **Ejecuta los tests** y verifica que pasen:
   ```bash
   python3 -m unittest -v
   ```
4. **Actualiza `todo.md`**: marca como ✅ **Done** las features implementadas y agrega las nuevas ideas pendientes.
5. En el resumen final al usuario indica qué se actualizó del README y de los tests (o por qué no fue necesario) y el resultado de los tests.

Un cambio no está terminado si el README, los tests o `todo.md` quedaron desactualizados.

## Contexto del proyecto

`myscan` automatiza el reconocimiento con `nmap` desde un menú interactivo en Python. Es material educativo del curso de Ethical Hacking (USIL), módulo de reconocimiento. Reemplaza el flujo manual de descubrir hosts y luego escanear versiones host por host.

- Python 3.8+, **solo librería estándar** (sin dependencias).
- Llama a `nmap` mediante `subprocess`.
- Requiere **root** (`-sS` usa sockets raw); `main()` valida `os.geteuid()`.
- Todo el código vive en `main.py`; los tests en `test_main.py`.
- Objetivo de diseño: **lo más sencillo posible**. Es para aprender, prioriza código legible sobre abstracciones.

## Mapa del código (`main.py`)

| Función | Responsabilidad |
|---|---|
| `ejecutar(cmd, capturar)` | Imprime y ejecuta un comando; devuelve stdout si `capturar=True`. |
| `host_discovery()` | Opción 1. `nmap -sn <red> -T4 --disable-arp-ping -oX -` (sin ARP para tener TTL real); `.0` → `/24`; guarda hosts vivos en `archivo_hosts(red)` (`IP<TAB>MAC<TAB>fabricante<TAB>TTL<TAB>SO`). |
| `sistema_operativo(ttl)` | TTL → `Unknown` (0) / `Linux/Unix` (≤64) / `Windows` (≤128) / `Cisco/Network` (≤255). |
| `ttl_de_host(host)` | TTL de un `<host>` del XML: `reason_ttl` del status o, si es 0, del primer puerto. |
| `mac_de_host(host)` | `(mac, fabricante)` de un `<host>` del XML, `("-", "-")` si no hay. |
| `parsear_discovery(xml)` | Extrae `{ip, mac, fabricante, ttl, so}` de hosts `up` del XML; MAC/fabricante `-` si no hay. |
| `archivo_hosts(red)` | `192.168.2.0/24` → `resultados/host-discovery/hosts-192.168.2.0-24.txt`. |
| `elegir_archivo_hosts()` | Lista `resultados/host-discovery/hosts-*.txt`; usa el único o pide elegir. |
| `leer_hosts(archivo)` | Devuelve `[{ip, mac, fabricante, ttl, so}]`; acepta archivos antiguos con menos columnas. |
| `mostrar_hosts(hosts)` / `ver_hosts(archivo)` | Lista numerada IP/MAC/fabricante / opción 3. |
| `SALIDAS_BLOQUEADAS`, `salidas_bloqueadas(extras)` | Detecta `-oN/-oX/-oA/-oG` en los parámetros extra (la opción 4 no escanea si hay alguno). |
| `DEFAULTS`, `TIPOS_SCAN`, `clave()`, `combinar(extras)` | Parámetros por defecto del escaneo de versiones y reglas de override (`-T*`, `-v*`, tipo de scan `-sS/-sT/...`). |
| `DIR_DISCOVERY`, `DIR_SINGLE` | `resultados/host-discovery` (opción 1 y resultados de 2 y 5) y `resultados/single` (opción 4). No mezclar. |
| `escanear_versiones(ip, puertos, extras, destino)` | `nmap` + `combinar(extras)` + `-p` opcional; guarda `<destino>/ip-X-X-X-X/puertosversion-AAAAMMDD-HHMMSS.{nmap,xml,json}` y muestra SO por TTL y MAC/fabricante. |
| `xml_a_json(xml, json)` | Convierte el XML de nmap a JSON (`comando`, `fecha`, `hosts[].mac/fabricante/ttl/so/puertos[]`) y lo devuelve. Conserva el XML. |
| `escanear_ip()` | Opción 4. Pide IP y parámetros extra (`shlex.split`), muestra ejemplo de override. |
| `escanear_host_discovery(ip)` | `-p- --open` para encontrar puertos, luego `escanear_versiones` con esos puertos. |
| `escanear_rango()` | Opción 2. Aplica `escanear_host_discovery` a cada host del discovery elegido. |
| `escanear_un_host()` | Opción 5. Elige un host de un discovery y aplica `escanear_host_discovery`. |
| `mostrar_archivos(archivos)` | Imprime dónde se guardaron los resultados. |
| `main()` | Validación de root; llama a `menu()` y captura `KeyboardInterrupt`/`EOFError` (Ctrl+C en el menú: salida limpia, código 0). |
| `menu()` | Cada opción corre dentro de `try/except KeyboardInterrupt`: Ctrl+C durante una opción la cancela y vuelve al menú. Bucle del menú (1 discovery, 2 escanear discovery, 3 ver discovery, 4 escanear IP, 5 escanear un host del discovery, 0 salir). |

## Comandos

```bash
python3 -m unittest -v      # tests (no requieren root ni ejecutan nmap)
sudo python3 main.py        # ejecución real (la hace el usuario)
```

## Convenciones

- Código, mensajes de consola, comentarios y documentación en **español** (sin tildes en los mensajes de consola, como el código actual).
- Solo librería estándar; no añadir dependencias (tampoco `pytest`: los tests usan `unittest` + `unittest.mock`).
- Mensajes de consola con prefijos: `[+]` ejecutando, `[*]` información/resultado, `[-]` error o aviso.
- Al terminar un escaneo, **siempre** mostrar dónde se guardaron los resultados.
- Los resultados se guardan con fecha y hora para no sobrescribir el historial; el comando usado debe quedar registrado (`.nmap` línea 1 y campo `comando` del `.json`).
- Los parámetros extra de la opción 4 no pueden incluir `-oN/-oX/-oA/-oG` (bloqueados por `salidas_bloqueadas`): la salida la define el script.

## Tests (`test_main.py`)

- Nunca ejecutan `nmap` real: se simula `main.ejecutar` (y `builtins.input`, `os.geteuid`) con `unittest.mock.patch`.
- Los tests que tocan disco heredan de `EnCarpetaTemporal` (hacen `chdir` a un directorio temporal).
- Para parseo, usar muestras reales de salida `-oG` / XML de nmap como constantes (`XML_DISCOVERY`, `GREP_PUERTOS`, `XML_EJEMPLO`).

## Precauciones

- Los agentes **no** deben ejecutar `sudo` ni escaneos reales por su cuenta: corre los tests y pide al usuario que ejecute el script.
- Para pruebas manuales sin root se puede usar `nmap -sT` contra `127.0.0.1`.
- **Nunca** escanear redes o hosts de terceros; solo el laboratorio autorizado por el usuario.
- La carpeta `resultados/` (en `.gitignore`) contiene resultados generados (a menudo propiedad de root); no borrarla ni modificarla sin pedirlo.
