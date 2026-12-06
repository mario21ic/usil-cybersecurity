# TODO

Lista de features de `myscan`. Las marcadas con ✅ **Done** ya están implementadas; las demás son mejoras sencillas que podrían agregarse.

## Implementadas

### Ejecución
- [x] ✅ **Done** — Validación de root antes de escanear (`os.geteuid()`)
- [x] ✅ **Done** — Menú interactivo (1 discovery, 2 escanear discovery, 3 ver discovery, 4 escanear IP, 0 salir)
- [x] ✅ **Done** — Mensaje de opción inválida en el menú
- [x] ✅ **Done** — Mostrar cada comando nmap antes de ejecutarlo (`[+] Ejecutando: ...`)

### Host discovery (opción 1 y 3)
- [x] ✅ **Done** — Ping scan `nmap -sn` de una subred
- [x] ✅ **Done** — IP terminada en `.0` se interpreta como `/24`
- [x] ✅ **Done** — Guardar hosts vivos en disco por red (`basic/hosts-192.168.2.0-24.txt`)
- [x] ✅ **Done** — Ver hosts de un discovery guardado
- [x] ✅ **Done** — Elegir entre varios discovery guardados (o usar el único directamente)

### Escaneo de puertos y versiones (opción 2 y 4)
- [x] ✅ **Done** — Opción 2: escanear todos los puertos (`-p- --open`) de cada host del discovery y luego versiones (`-sV`) solo de los abiertos
- [x] ✅ **Done** — Opción 4: escaneo directo de versiones de una IP (`nmap -Pn -sS -sV -T4 -v <ip>`)
- [x] ✅ **Done** — Opción 4: parámetros extra con override de los default (`-T*`, `-v*`, tipo de scan `-sS/-sT/...`)
- [x] ✅ **Done** — Opción 4: mostrar comando por defecto y un ejemplo de override

### Resultados
- [x] ✅ **Done** — Carpeta por IP (`basic/nmap/ip-X-X-X-X/`)
- [x] ✅ **Done** — Nombre con fecha y hora (`puertosversion-AAAAMMDD-HHMMSS`) para no sobrescribir
- [x] ✅ **Done** — Formato `.nmap` (salida normal)
- [x] ✅ **Done** — Formato `.xml`
- [x] ✅ **Done** — Formato `.json` generado desde el XML (ip, puerto, protocolo, estado, servicio, producto, versión)
- [x] ✅ **Done** — Comando usado y fecha registrados en `.nmap` y `.json`
- [x] ✅ **Done** — Mostrar dónde se guardaron los resultados al terminar

### Calidad
- [x] ✅ **Done** — Tests unitarios con `unittest` (sin root ni nmap real)
- [x] ✅ **Done** — `README.md` completo
- [x] ✅ **Done** — `AGENTS.md` con la regla de actualizar README y tests en cada cambio

## Pendientes (bajo esfuerzo)

### Ejecución
- [ ] Validar que `nmap` esté instalado (`shutil.which("nmap")`) al iniciar
- [ ] Validar formato de IP / subred con el módulo `ipaddress` antes de lanzar nmap
- [ ] Salir limpio con `Ctrl+C` (capturar `KeyboardInterrupt` y mostrar mensaje)
- [ ] Bloquear `-oN/-oX/-oA/-oG` en los parámetros extra de la opción 4
- [ ] Opción para escanear solo un host de un discovery (elegir de la lista)

### Host discovery
- [ ] Guardar también el resultado del discovery en `.nmap` / `.xml` con fecha y hora
- [ ] Mostrar MAC y fabricante de los hosts (nmap lo da en redes locales)
- [ ] Permitir parámetros extra en el discovery (ej. `-PE`, `-PS22,80`)

### Escaneos
- [ ] Parámetros extra también en la opción 2
- [ ] Escaneo UDP de puertos comunes (`-sU --top-ports 20`)
- [ ] Opción para scripts por defecto (`-sC`) o detección de SO (`-O`) con un solo número de menú
- [ ] Mostrar duración de cada escaneo

### Resultados
- [ ] Resumen en consola al terminar (tabla IP / puerto / servicio / versión leída del JSON)
- [ ] Opción de menú para listar escaneos guardados de una IP
- [ ] Reporte HTML desde el XML con `xsltproc`
- [ ] Exportar un CSV con todos los puertos/servicios encontrados
- [ ] `.gitignore` para `basic/` y `__pycache__/`
