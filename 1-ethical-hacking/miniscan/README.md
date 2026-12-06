# miniscan

Escáner de red minimalista escrito en Go, inspirado en `nmap`. Hecho con fines **educativos** para el curso de Ethical Hacking (USIL).

Hace dos cosas:

1. **Descubre hosts** con un ping ICMP Echo (socket raw) e intenta adivinar el sistema operativo a partir del **TTL** de la respuesta.
2. **Escanea puertos TCP** (TCP connect) sobre una lista fija de puertos comunes, solo en los hosts que respondieron.

> ⚠️ **Aviso legal:** escanea únicamente redes y equipos que te pertenezcan o para los que tengas autorización explícita. El escaneo no autorizado puede ser ilegal.

## Requisitos

- Go **1.26+**
- Privilegios de **root / sudo** (o `CAP_NET_RAW` en Linux): el ping usa un socket raw `ip4:icmp`.
- Dependencia: `golang.org/x/net` (`icmp`, `ipv4`).

## Compilación

```bash
go mod download
go build -o miniscan .
```

## Uso

```bash
sudo ./miniscan <subnet>|<ip-address>
```

| Entrada | Interpretación |
|---|---|
| IP que **termina en `.0`** (ej. `192.168.1.0`) | Subred `/24`: escanea de `.1` a `.254` |
| Cualquier otra IPv4 (ej. `192.168.1.10`) | Escanea solo ese host |

Ejemplos:

```bash
sudo ./miniscan 192.168.1.10     # un solo host
sudo ./miniscan 192.168.1.0      # toda la subred 192.168.1.0/24
sudo go run . 10.0.0.0           # sin compilar
```

### Salida de ejemplo

```text
### Starting

======
Host: 192.168.1.10 is up, TTL = 64, Type: Linux/Unix
Checking ports
Port 22 opened
Port 80 opened

### Finished
```

Para una subred se imprime además `Subnet`, `First IP` y `Last IP`. Los hosts sin respuesta muestran `is down or not responding` y `Skipping port check`.

## Cómo funciona

### Descubrimiento de hosts (`checkHost`)

- Envía un ICMP Echo Request (ID = PID, Seq = 1, payload `"ping"`).
- Espera respuesta durante **2 segundos**.
- Lee el TTL del paquete recibido y clasifica:

| TTL | Tipo estimado |
|---|---|
| ≤ 64 | Linux/Unix |
| 65–128 | Windows |
| 129–255 | Cisco/Network Device |

> La heurística de TTL es aproximada: el TTL inicial disminuye con cada salto y puede estar modificado.

### Escaneo de puertos (`checkPort`)

- TCP connect (`net.DialTimeout`) con timeout de **1 segundo** por puerto.
- Solo se imprimen los puertos **abiertos**; cerrados o filtrados se omiten.
- El escaneo es **secuencial** (un puerto y un host a la vez).

### Puertos escaneados

| Categoría | Puertos |
|---|---|
| Red y Web | 20, 21 (FTP), 22 (SSH), 23 (Telnet), 25 (SMTP), 53 (DNS), 67, 68 (DHCP), 80 (HTTP), 110 (POP3), 123 (NTP), 143 (IMAP), 443 (HTTPS), 465 (SMTPS), 587 (Submission), 993 (IMAPS), 995 (POP3S) |
| Windows / AD | 88 (Kerberos), 135 (MSRPC), 137–139 (NetBIOS), 389 (LDAP), 445 (SMB), 636 (LDAPS), 3389 (RDP), 5985, 5986 (WinRM) |
| Linux / monitoreo | 111 (RPCbind), 514 (Syslog), 873 (Rsync), 2049 (NFS), 9090 (Cockpit/Prometheus), 9100 (Node Exporter) |
| Bases de datos | 1433 (MSSQL), 1521 (Oracle), 3306 (MySQL), 5432 (PostgreSQL), 6379 (Redis), 27017 (MongoDB) |
| Apps / contenedores | 2375, 2376 (Docker), 3000, 5000, 6443 (Kubernetes API), 8000, 8080, 8081, 8443 |

## Limitaciones conocidas

- Solo IPv4 y solo subredes `/24` (detectadas por el sufijo `.0`).
- Requiere root; sin privilegios termina con error (`log.Fatal`).
- Hosts que bloquean ICMP se reportan como caídos y **no** se les escanean puertos.
- Solo TCP: los puertos típicamente UDP de la lista (53, 67, 68, 123, 137, 138, 514) se prueban vía TCP.
- Escaneo secuencial: una /24 completa puede tardar varios minutos.
- Entradas inválidas provocan `panic` (`netip.MustParseAddr` / `MustParsePrefix`).
- Abre un socket ICMP nuevo por host, y cualquier respuesta ICMP recibida se considera válida (no se filtra por ID/origen).

## Estructura

```text
miniscan/
├── go.mod      # módulo y dependencias (golang.org/x/net)
├── go.sum
└── main.go     # todo el código: checkHost, checkPort, replaceLastOctet, main
```
