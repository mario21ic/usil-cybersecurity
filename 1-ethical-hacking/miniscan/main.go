package main

import (
	"fmt"
	"log"
	"net"
	"net/netip"
	"os"
	"strings"
	"time"

	"golang.org/x/net/icmp"
	"golang.org/x/net/ipv4"
)

func checkHost(host string) bool {
	// conn, err := icmp.ListenPacket("udp4", "127.0.0.1") // No root
	conn, err := icmp.ListenPacket("ip4:icmp", "0.0.0.0")
	if err != nil {
		log.Fatal(err)
	}
	defer conn.Close()

	pconn := conn.IPv4PacketConn()
	_ = pconn.SetControlMessage(ipv4.FlagTTL, true)

	msg := icmp.Message{
		Type: ipv4.ICMPTypeEcho,
		Code: 0,
		Body: &icmp.Echo{ID: os.Getpid() & 0xffff, Seq: 1, Data: []byte("ping")},
	}
	wb, _ := msg.Marshal(nil)

	// if _, err := conn.WriteTo(wb, &net.UDPAddr{IP: net.ParseIP("127.0.0.1")}); err != nil { // No root
	if _, err := conn.WriteTo(wb, &net.IPAddr{IP: net.ParseIP(host)}); err != nil {
		log.Fatal(err)
		return false
	}

	_ = pconn.SetReadDeadline(time.Now().Add(2 * time.Second))
	buf := make([]byte, 1500)
	_, cm, _, err := pconn.ReadFrom(buf)
	if err != nil {
		// log.Fatal("Sin respuesta:", err)
		fmt.Printf("Host: %s is down or not responding\n", host)
		return false
	}

	if cm != nil && cm.TTL > 0 {
		hosttype := "Unknown"
		if cm.TTL <= 64 {
			hosttype = "Linux/Unix"
		} else if cm.TTL <= 128 {
			hosttype = "Windows"
		} else if cm.TTL <= 255 {
			hosttype = "Cisco/Network Device"
		}

		fmt.Printf("Host: %s is up, TTL = %d, Type: %s\n", host, cm.TTL, hosttype)
		// } else {
		//      fmt.Println("Respondió, pero no se pudo leer el TTL")
	}
	return true
}

func checkPort(ip string, port string) {
	var timeout = 1 * time.Second

	conn, err := net.DialTimeout("tcp", ip+":"+port, timeout)

	if err != nil {
		// fmt.Printf("Port %s closed/filtered\n", port)
		return
	}
	fmt.Printf("Port %s opened\n", port)
	conn.Close()
}

func replaceLastOctet(ip string, newOctet string) string {
	idx := strings.LastIndex(ip, ".")
	if idx == -1 {
		return ip
	}
	return ip[:idx+1] + newOctet
}

func main() {
	if len(os.Args) < 2 {
		fmt.Println("Usage: miniscan <subnet>|<ip-address>")
		fmt.Println("example: miniscan 192.168.1.0")
		return
	}
	//fmt.Println("Program:", os.Args[0])
	fmt.Println("### Starting\n")
	//fmt.Println("All user args:", os.Args[1:])
	address := os.Args[1]
	var first_ip, last_ip netip.Addr

	if !strings.HasSuffix(address, ".0") {
		//fmt.Println("Es una IP")
		first_ip = netip.MustParseAddr(address)
		last_ip = first_ip
	} else {
		//fmt.Println("Es una Subnet")
		prefix := netip.MustParsePrefix(address + "/24")
		first_ip = prefix.Masked().Addr()
		first_ip = first_ip.Next() // avoid .0 address

		last_ip = first_ip
		for ip := first_ip; prefix.Contains(ip); ip = ip.Next() {
			last_ip = ip
		}

		fmt.Println("Subnet:", prefix)
		last_ip = last_ip.Prev()
		fmt.Println("First IP", first_ip)
		fmt.Println("Last IP", last_ip)
	}

	// 2. Iterar desde firstIP hasta lastIP
	for ip := first_ip; ip.IsValid() && ip.Compare(last_ip) <= 0; ip = ip.Next() {
		fmt.Print("======\n")
		result := checkHost(ip.String())
		if result {
			fmt.Println("Checking ports")
		} else {
			fmt.Println("Skipping port check")
			continue
		}

		ports := []string{
			// Red y Web básicos
			"20", "21", // FTP
			"22",       // SSH / SFTP
			"23",       // Telnet
			"25",       // SMTP
			"53",       // DNS
			"67", "68", // DHCP
			"80",  // HTTP
			"110", // POP3
			"123", // NTP
			"143", // IMAP
			"443", // HTTPS
			"465", // SMTPS
			"587", // SMTP (Submission)
			"993", // IMAPS
			"995", // POP3S

			// Windows / Active Directory / Compartición de archivos
			"88",   // Kerberos
			"135",  // MSRPC (Windows RPC)
			"137",  // NetBIOS Name Service
			"138",  // NetBIOS Datagram Service
			"139",  // NetBIOS Session Service
			"389",  // LDAP
			"445",  // SMB / CIFS
			"636",  // LDAPS
			"3389", // RDP (Escritorio Remoto)
			"5985", // WinRM (HTTP)
			"5986", // WinRM (HTTPS)

			// Linux / Acceso remoto y monitoreo
			"111",  // RPCbind / NFS
			"514",  // Syslog
			"873",  // Rsync
			"2049", // NFS
			"9090", // Cockpit / Prometheus
			"9100", // Node Exporter

			// Bases de datos y Caché
			"1433",  // Microsoft SQL Server
			"1521",  // Oracle DB
			"3306",  // MySQL / MariaDB
			"5432",  // PostgreSQL
			"6379",  // Redis
			"27017", // MongoDB

			// Servidores de aplicaciones, Contenedores y Desarrollo
			"2375", // Docker (sin cifrar)
			"2376", // Docker (TLS)
			"3000", // Node.js / Grafana / Dev
			"5000", // Flask / Docker Registry
			"6443", // Kubernetes API
			"8000", // HTTP Alt / Python / Django
			"8080", // HTTP Proxy / Tomcat / Alt
			"8081", // HTTP Alt / Nexus / Proxy
			"8443", // HTTPS Alt
		}

		for _, port := range ports {
			checkPort(ip.String(), port)
		}

		//_, err = conn.Write([]bytw("Hello Server\n"))
		//if err != nil {
		//  fmt.Println("Error writing:', err)
		//}
	}
	fmt.Println("\n### Finished")
}
