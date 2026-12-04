package main

import (
  "fmt"
  "net"
)

func main() {
  conn, err := net.Dial("tcp", "localhost:8080")
  if err != nil {
    fmt.Println("Error connecting:", err)
    return
  }
  defer conn.Close()

  fmt.Println("Connected successfully")

  //_, err = conn.Write([]bytw("Hello Server\n"))
  //if err != nil {
  //  fmt.Println("Error writing:', err)
  //}
}
