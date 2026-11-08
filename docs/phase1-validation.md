# Phase 1: functional validation of the reference architecture

Date of tests: 2026-11-08. Environment: Windows 11, Docker Desktop (WSL2),
Mosquitto 2.0.22 (image eclipse-mosquitto:2.0), Python 3.12.4, paho-mqtt 2.2.0.

| Check                 | Success criterion                          | Observed result                                                             | Evidence                                 |
| --------------------- | ------------------------------------------ | --------------------------------------------------------------------------- | ---------------------------------------- |
| Broker start          | Service starts without error               | Mosquitto 2.0.22 running, listener on TCP/1883 (IPv4 and IPv6)              | broker.log                               |
| Publisher connection  | Connection established                     | ESP32-01 connected to localhost:1883                                        | publisher-run1.log, publisher-run2.log   |
| MQTT publication      | Messages published                         | 30 cycles x 2 topics = 60 messages per run, all confirmed                   | publisher-run1.log                       |
| Subscriber connection | Subscription established                   | Subscribed to iot/+/temperature and iot/+/humidity                          | subscriber-run1.log                      |
| Reception             | Expected values received                   | 30/30 messages per metric, rate 100.0%, 0 invalid messages                  | subscriber-run1.log, validation-run1.csv |
| Repeatability         | Transmission continues over several cycles | 2 identical runs of 30 cycles, same values (same seed), no difference found | validation-run1.csv, validation-run2.csv |
| Logs                  | Connections and exchanges visible          | Connections, subscriptions and publications present in the broker log       | broker.log                               |

Limits of the simulation: the ESP32 is a Python script, not firmware; the
Raspberry Pi is represented by a Docker container (no ARM hardware emulation).
