# Syllabus de preparación para el eJPT

Actualizado: 22 de diciembre de 2026

Este plan cubre los cuatro dominios del eJPT en 8 semanas, con 8 a 10 horas semanales, salas de TryHackMe y laboratorios de otras plataformas gratuitas. La carga horaria es una estimación; si dispones de menos horas, alarga las semanas 3, 6 y 7 antes que recortar temas.

## El examen

El eJPT es un laboratorio práctico de 48 horas con 45 preguntas. Desde marzo de 2026 tiene [10 preguntas más que antes](https://ine.com/newsroom/ine-security-launches-updated-ejpt-certification-with-expanded-web-app-testing-recon-training-and-offensive-ai), y la formación oficial suma Nikto, Gobuster y pruebas de WordPress. Muchas guías en internet aún describen la versión de 35.

| Dominio | Peso | Qué te piden | Semanas |
| --- | --- | --- | --- |
| Pentesting de host y red | 35% | Modificar exploits, Metasploit, pivoting, fuerza bruta y hashes | 3, 5 y 7 |
| Metodologías de evaluación | 25% | Hosts, puertos, sistema operativo, OSINT y criticidad de vulnerabilidades | 1 y 2 |
| Auditoría de host y red | 25% | Extraer datos, usuarios y hashes del equipo comprometido; transferir archivos | 6 |
| Pentesting web | 15% | Reconocimiento web, rutas ocultas, vulnerabilidades y fuerza bruta de logins | 4 y 5 |

Pesos y objetivos: [página oficial de INE](https://ine.com/security/certifications/ejpt-certification).

- **Aprobación:** 70%, según [esta guía de diciembre de 2026](https://cursosdeciberseguridad.com/en/ejpt-junior-penetration-tester-review/). La página pública de INE no lo indica, así que confírmalo al comprar.
- **Voucher:** vence a los 180 días de la compra e incluye un segundo intento, que debes entregar dentro de los 14 días posteriores a reprobar y antes del vencimiento.
- **Costo:** unos USD 299 con 3 meses de formación, o USD 250 el voucher solo, que exige una suscripción activa ([misma guía](https://cursosdeciberseguridad.com/en/ejpt-junior-penetration-tester-review/), sin impuestos). Revisa la renovación automática antes de pagar.
- **Vigencia del certificado:** 3 años.

## Punto de partida

Tus informes de Basic Pentesting y Blue ya cubren buena parte de la enumeración y la explotación. El plan dedica más tiempo a lo que no aparece en ellos.

| Ya practicado en los Labs 1 y 2 | Por trabajar |
| --- | --- |
| Nmap, scripts NSE, WhatWeb | OSINT y descubrimiento de hosts en una subred |
| Gobuster | Nikto, WPScan, SQLi, XSS, subida de archivos |
| enum4linux, smbclient, NetExec | FTP, NFS, MySQL y SNMP |
| searchsploit y Metasploit con EternalBlue | Adaptar un exploit público a mano |
| Hydra contra SSH, ssh2john y John | Hydra contra formularios web y hashes de Windows y Linux |
| Escalada con sudo en Linux | Escalada en Windows, SUID y cron |
| Sesión de Meterpreter | **Pivoting**, hashdump y transferencia de archivos |

## Plan por semanas

Pasa de semana cuando cumplas el criterio de avance, no cuando se acabe el calendario. Reserva la última hora de cada semana para actualizar tus notas con los comandos que funcionaron.

### Semana 1: reconocimiento y escaneo

Temas: OSINT (whois, DNS, correos, Google dorks), barrido de subredes, puertos TCP y UDP, versiones y sistema operativo.

- [ ] [Passive Reconnaissance](https://tryhackme.com/room/passiverecon)
- [ ] [Google Dorking](https://tryhackme.com/room/googledorking) y [OhSINT](https://tryhackme.com/room/ohsint)
- [ ] [Nmap Live Host Discovery](https://tryhackme.com/room/nmap01)
- [ ] [Nmap](https://tryhackme.com/room/furthernmap)

**Avanzas si** partes de una subred /24 y entregas una tabla de hosts, sistema operativo, puertos y versiones sin consultar una guía.

### Semana 2: servicios y vulnerabilidades

Temas: enumeración de SMB, FTP, NFS, SSH, MySQL y SNMP; búsqueda de CVE; prioridad según impacto y CVSS.

- [ ] [Network Services](https://tryhackme.com/room/networkservices)
- [ ] [Kenobi](https://tryhackme.com/room/kenobi)
- [ ] [Nessus](https://tryhackme.com/room/rpnessusredux)

**Avanzas si** para cada servicio de una máquina nueva indicas versión, CVE probable, criticidad y siguiente paso.

### Semana 3: explotación y Metasploit

Temas: módulos auxiliares y exploits, payloads staged y stageless, msfvenom, multi/handler, sesiones, y modificación de exploits públicos.

- [ ] [Metasploit: Introduction](https://tryhackme.com/room/metasploitintro)
- [ ] [Ice](https://tryhackme.com/room/ice)
- [ ] [Ignite](https://tryhackme.com/room/ignite), adaptando el exploit público a mano en vez de usar Metasploit

**Avanzas si** obtienes una shell con Metasploit y otra con un exploit cuyo objetivo, puerto y payload cambiaste tú.

### Semana 4: aplicaciones web

Temas: Nikto, Gobuster, Burp Suite, SQLi, XSS, inyección de comandos, inclusión de archivos y subida de archivos.

- [ ] [Vulnversity](https://tryhackme.com/room/vulnversity)
- [ ] [OWASP Juice Shop](https://tryhackme.com/room/owaspjuiceshop)
- [ ] [SQLMAP](https://tryhackme.com/room/sqlmap)
- [ ] [Pickle Rick](https://tryhackme.com/room/picklerick)

**Avanzas si** encuentras rutas ocultas y pasas de una falla web a una shell en menos de 2 horas.

### Semana 5: CMS, fuerza bruta y hashes

Temas: WPScan, usuarios y plugins de WordPress, Hydra contra formularios, identificación de hashes, John y Hashcat.

- [ ] [Hydra](https://tryhackme.com/room/hydra)
- [ ] [Crack the hash](https://tryhackme.com/room/crackthehash)
- [ ] [ColddBox: Easy](https://tryhackme.com/room/colddboxeasy)
- [ ] [Mr Robot](https://tryhackme.com/room/mrrobot)

**Avanzas si** armas de memoria un ataque de Hydra a un formulario POST y eliges el modo de Hashcat correcto para NTLM y sha512crypt.

### Semana 6: auditoría y post-explotación

Este dominio vale 25% y se responde mirando dentro del equipo comprometido. Temas: usuarios, grupos, red, procesos, credenciales en archivos, hashdump, /etc/shadow, transferencia de archivos y escalada.

- [ ] [Linux Privilege Escalation](https://tryhackme.com/room/linprivesc)
- [ ] [Windows PrivEsc](https://tryhackme.com/room/windows10privesc)
- [ ] Repetir [Blue](https://tryhackme.com/room/blue) con hashdump y crackeo, que quedó pendiente en tu informe del Lab 2
- [ ] Transferir un archivo en ambos sentidos con Python, certutil, SMB y Meterpreter

**Avanzas si** en 20 minutos extraes de Linux y de Windows usuarios, interfaces, rutas, credenciales y hashes.

### Semana 7: pivoting

Es la brecha principal frente a tus labs. Practica en LittlePivoting de DockerLabs o en una red propia, porque las salas de una sola máquina no permiten ensayar rutas.

- [ ] Desplegar LittlePivoting o montar en VirtualBox tres máquinas: Kali en la red A, un pivote vulnerable con interfaces en A y B, y un objetivo solo en la red B
- [ ] Comprometer el pivote, agregar la ruta y escanear la red B
- [ ] Llegar a un servicio web de la red B con reenvío de puertos
- [ ] [Internal](https://tryhackme.com/room/internal), difícil: úsala para el reenvío de puertos por SSH, con guía si te bloqueas

Secuencia base, donde 10.10.20.0/24 es la red B:

```bash
# En la sesión de Meterpreter del pivote
ipconfig
run post/multi/manage/autoroute SUBNET=10.10.20.0 NETMASK=255.255.255.0
portfwd add -l 8080 -p 80 -r 10.10.20.5
background

# En msfconsole
use auxiliary/scanner/portscan/tcp
set RHOSTS 10.10.20.5
set PORTS 1-1000
run

# En Kali, a través del reenvío
nmap -sT -sV -Pn -p 8080 127.0.0.1

# Alternativa con acceso SSH al pivote
ssh -L 8080:10.10.20.5:80 usuario@IP_PIVOTE
```

**Avanzas si** comprometes el objetivo de la red B desde Kali dos veces, la segunda sin notas.

### Semana 8: simulacro y repaso

- [ ] Hacer el simulacro de la sección siguiente
- [ ] Repasar solo los temas en los que fallaste
- [ ] Descansar el día previo al examen

## Challenges de TryHackMe

Resuelve estos ocho challenges sin guía, cada uno al terminar las salas de su semana. Calcula de 1 a 2 horas por challenge y consulta una pista solo tras 45 minutos bloqueado. Todos son de dificultad fácil.

| Semana | Challenge | Qué practicas (contiene pistas) | Dominio |
| --- | --- | --- | --- |
| 2 | [Bounty Hacker](https://tryhackme.com/room/cowboyhacker) | FTP anónimo, Hydra contra SSH y sudo | Evaluación |
| 3 | [tomghost](https://tryhackme.com/room/tomghost) | Tomcat por AJP, el servicio que quedó sin explotar en tu Lab 1 | Host y red |
| 4 | [RootMe](https://tryhackme.com/room/rrootme) | Rutas ocultas, evasión del filtro de subida y SUID | Web |
| 4 | [Simple CTF](https://tryhackme.com/room/easyctf) | SQLi en un CMS con un exploit público que hay que adaptar | Web, host y red |
| 5 | [Brute It](https://tryhackme.com/room/bruteit) | Hydra contra un formulario, clave SSH y hashes de Linux | Host y red |
| 5 | [LazyAdmin](https://tryhackme.com/room/lazyadmin) | CMS con respaldo expuesto y credenciales reutilizables | Web |
| 6 | [Wgel CTF](https://tryhackme.com/room/wgelctf) | Extraer archivos del equipo comprometido | Auditoría |
| 6 | [Anthem](https://tryhackme.com/room/anthem) | Windows: reconocimiento web, RDP y archivos ocultos | Auditoría |

Si te sobra tiempo, sigue en este orden:

- [ ] [Source](https://tryhackme.com/room/source): Webmin vulnerable, con Metasploit.
- [ ] [Archangel](https://tryhackme.com/room/archangel): inclusión de archivos locales (LFI).
- [ ] [All in One](https://tryhackme.com/room/allinonemj): WordPress con varios caminos de entrada.
- [ ] [Blaster](https://tryhackme.com/room/blaster): acceso y escalada en Windows.
- [ ] [Anonymous](https://tryhackme.com/room/anonymous), medio: FTP, SMB y cron.

No abras antes de tiempo Startup, Blog ni Relevant: están reservados para el simulacro. [Attacktive Directory](https://tryhackme.com/room/attacktivedirectory) conviene dejarlo para después, porque Active Directory no figura entre los objetivos publicados del eJPT.

## Otras plataformas gratuitas

Dos bloques son parte del plan: Web Security Academy en la semana 4 y LittlePivoting en la semana 7. El resto son alternativas: úsalas para reemplazar un challenge o para reforzar un tema en el que fallaste.

| Semana | Plataforma | Laboratorio | Qué practicas (contiene pistas) |
| --- | --- | --- | --- |
| 2 | [DockerLabs](https://dockerlabs.es/) | Allien, fácil | Enumeración SMB anónima y fuerza bruta |
| 3 | [DockerLabs](https://dockerlabs.es/) | FirstHacking, muy fácil | Exploit público contra vsftpd 2.3.4 |
| 3 | [DockerLabs](https://dockerlabs.es/) | Ejotapete, fácil | Drupal con Metasploit y escalada por SUID |
| **4** | [Web Security Academy](https://portswigger.net/web-security/learning-paths/server-side-vulnerabilities-apprentice) (PortSwigger) | **Server-side vulnerabilities**, 16 labs de nivel inicial | SQLi, subida de archivos, inyección de comandos, path traversal, autenticación y control de acceso |
| 4 | [Web Security Academy](https://portswigger.net/web-security/cross-site-scripting) (PortSwigger) | Labs iniciales de XSS | XSS reflejado y almacenado |
| 4 | [DockerLabs](https://dockerlabs.es/) | Injection, fácil | SQLi manual y con sqlmap |
| 5 | [DockerLabs](https://dockerlabs.es/) | WalkingCMS, fácil | WPScan, WordPress y reverse shell |
| 5 | [DockerLabs](https://dockerlabs.es/) | Trust, muy fácil | Gobuster, Hydra contra SSH y sudo |
| 6 | [The Hackers Labs](https://thehackerslabs.com/cocido-andaluz/) | Cocido Andaluz, principiante | Windows: FTP, web shell y escalada a SYSTEM |
| 6 | [VulnHub](https://www.vulnhub.com/entry/symfonos-1,322/) | symfonos: 1, principiante | Samba, WordPress y SUID en Linux |
| **7** | [DockerLabs](https://dockerlabs.es/) | **LittlePivoting**, medio | Tres redes encadenadas con Chisel, Socat y Proxychains |

Si terminas LittlePivoting con holgura, sigue con BigPivoting, que es difícil y está en la misma plataforma.

- **Web Security Academy** solo pide una cuenta gratuita y se resuelve en el navegador con [Burp Suite Community](https://portswigger.net/burp/communitydownload).
- **DockerLabs** corre en tu equipo con Docker. Úsalo dentro de tu máquina virtual Kali, porque son imágenes vulnerables creadas por la comunidad.
- **The Hackers Labs y VulnHub** se usan como máquinas virtuales. Conéctalas a una red solo-anfitrión, sin exponerlas a tu red de casa.

Para más práctica, [VulNyx](https://vulnyx.com/) ofrece máquinas virtuales adicionales y [Hack The Box Starting Point](https://help.hackthebox.com/en/articles/6007919-introduction-to-starting-point) combina máquinas gratuitas y de pago.

## Simulacro y examen

Reserva un fin de semana y resuelve sin guías cuatro retos: [Startup](https://tryhackme.com/room/startup), [Blog](https://tryhackme.com/room/blog), [Relevant](https://tryhackme.com/room/relevant) y tu red de pivoting con otro objetivo. Blog y Relevant son de dificultad media.

**Agenda el examen si** comprometes al menos tres de los cuatro, incluida la red de pivoting. Compra el voucher después de lograrlo, para no gastar los 180 días estudiando.

### Antes de empezar

- [ ] Confirmar en INE la nota mínima, las reglas y las herramientas permitidas
- [ ] Tener a mano tus notas de comandos por fase
- [ ] Preparar una tabla con host, interfaces, puertos, credenciales, hashes y acceso logrado

### Durante las 48 horas

1. Lee todas las preguntas primero, porque indican qué buscar.
2. Enumera toda la red antes de explotar.
3. En cada equipo comprometido revisa las interfaces: una segunda red apunta a pivoting.
4. Prueba cada credencial encontrada en los demás servicios del laboratorio.
5. Si llevas 60 minutos sin avanzar, cambia de host.
6. Guarda evidencia de cada respuesta y duerme al menos una noche.

## Fuentes

- [INE: página oficial del eJPT](https://ine.com/security/certifications/ejpt-certification): dominios, pesos, objetivos, voucher y vigencia.
- [INE: actualización de marzo de 2026](https://ine.com/newsroom/ine-security-launches-updated-ejpt-certification-with-expanded-web-app-testing-recon-training-and-offensive-ai): 45 preguntas y contenidos nuevos.
- [Guía independiente del eJPT](https://cursosdeciberseguridad.com/en/ejpt-junior-penetration-tester-review/): nota mínima y precios.
- [Base de salas de TryHackMe](https://github.com/adnan-kutay-yuksel/tryhackme-all-rooms-database): las salas y los challenges de este plan figuran como gratuitos, pero la lista es de la comunidad y el acceso puede haber cambiado.

* [DockerLabs](https://dockerlabs.es/): máquinas y dificultad.
* [Máquinas para preparar el eJPTv2, de beafn28](https://beafn28.gitbook.io/beafn28/preparar-ejptv2/maquinas) y [writeups de ak1t4](https://github.com/ak1ta4/ak1t4-writeups): técnicas de cada laboratorio. Contienen soluciones.
* [Writeup de LittlePivoting](https://racc0x.github.io/posts/littlepivoting): redes y herramientas. Contiene la solución.
