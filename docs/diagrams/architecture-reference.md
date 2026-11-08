```mermaid
flowchart LR
  subgraph PC["PC Windows 11"]
    PUB["publisher.py<br/>simulated ESP32-01"]
    SUB["subscriber.py"]
    subgraph DOCKER["Docker Desktop / WSL2 - network lab-net-ref"]
      BRK["mosquitto-ref<br/>Mosquitto 2.0.22<br/>TCP/1883, anonymous"]
    end
  end
  PUB -- "MQTT 1883 (clear text)<br/>iot/esp32-01/temperature, humidity" --> BRK
  BRK -- "iot/+/temperature<br/>iot/+/humidity" --> SUB
```
