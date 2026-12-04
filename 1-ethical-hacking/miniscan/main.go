package main

import (
	"fmt"
	"log"
	"net"
	"os"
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
		// 	fmt.Println("Respondió, pero no se pudo leer el TTL")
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

func main() {
	fmt.Print("Starting..\n\n")

	ips := []string{"localhost", "192.168.3.11", "192.168.3.67", "192.168.3.1"}
	for _, ip := range ips {
		fmt.Print("======\n")
		fmt.Println("Host:", ip)
		// result := checkHost("192.168.3.67")
		result := checkHost(ip)
		fmt.Println("Result:", result)
		if result {
			fmt.Println("Host is up, checking ports...")
		} else {
			fmt.Println("Host is down, skipping port check.")
			continue
		}

		ports := []string{"22", "80", "443", "8080", "8081"}
		for _, port := range ports {
			checkPort(ip, port)
		}

		//_, err = conn.Write([]bytw("Hello Server\n"))
		//if err != nil {
		//  fmt.Println("Error writing:', err)
		//}
	}
}
