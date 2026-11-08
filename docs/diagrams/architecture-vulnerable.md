```mermaid
flowchart LR
  subgraph PC["PC Windows 11"]
    PUB["publisher.py<br/>simulated ESP32-01"]
    SUB["subscriber.py"]
    subgraph DOCKER["Docker Desktop / WSL2 - network lab-net-vuln"]
      BRK["mosquitto-vuln<br/>Mosquitto 2.0.22<br/>TCP/1883 and WebSocket 9001<br/>no TLS, anonymous + admin/admin, ACL #"]
    end
  end
  KALI["Kali VM (VirtualBox)<br/>192.168.56.101"]
  PUB -- "MQTT 1883 clear text" --> BRK
  BRK --> SUB
  KALI -- "host-only 192.168.56.0/24<br/>1883, 9001" --> BRK
```
