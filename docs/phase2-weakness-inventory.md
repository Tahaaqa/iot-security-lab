# Phase 2: preliminary inventory of weaknesses (vulnerable architecture)

Date: 2026-11-08. Scope: isolated lab only. Severity levels are provisional
hypotheses, to be confirmed or revised after the Phase 3 audit.

| ID  | Weakness                                                                         | Layer                          | Status                                                              | Evidence / planned test                                                | Provisional severity |
| --- | -------------------------------------------------------------------------------- | ------------------------------ | ------------------------------------------------------------------- | ---------------------------------------------------------------------- | -------------------- |
| W1  | Plain MQTT, no TLS on TCP/1883                                                   | Broker config                  | Configured; exposure of data to be confirmed                        | Phase 3: Wireshark capture from the host-only network                  | High                 |
| W2  | Anonymous connections accepted                                                   | Broker config                  | Observed                                                            | Broker log: connection without username, publish accepted              | High                 |
| W3  | Weak test account admin/admin accepted                                           | Broker config                  | Observed                                                            | Broker log: connection with `u'admin'`                                 | High                 |
| W4  | Permissive ACL: any client can read/write `#`, including another device's topics | Broker config                  | Observed (anonymous publish to `iot/esp32-02/temperature` accepted) | Phase 3: read/write tests per topic from Kali                          | High                 |
| W5  | Unneeded WebSocket listener on 9001                                              | Broker config / exposure       | Observed (port open)                                                | Phase 3: Nmap service detection                                        | Medium               |
| W6  | `passwd` and `acl.conf` world-readable, owner not mosquitto                      | Linux system (container files) | Observed (broker startup warnings)                                  | Broker log excerpt, `evidence/phase2-validation-vulnerable/broker.log` | Low                  |
| W7  | `$SYS` topics readable by anonymous clients (information disclosure)             | Broker config                  | Expected, not yet tested                                            | Phase 3: subscribe to `$SYS/#`                                         | Low                  |
| W8  | No logical segmentation between publisher, subscriber and broker                 | Architecture                   | Expected (single Docker network)                                    | Phase 3: review of network layout                                      | Medium               |

Out of scope / not assessed: ESP32 firmware (simulated by a Python script, no
version or binary to analyse), so no firmware vulnerability is claimed.
Limits of the simulation: no ARM hardware emulation, Docker network is not a
802.1Q VLAN.
