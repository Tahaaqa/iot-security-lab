# Phase 3: audit of the vulnerable architecture

Date: 2026-11-08. Source: Kali VM 192.168.56.101 (Nmap 7.991, Wireshark 4.6.9,
mosquitto clients 2.1.2). Target: 192.168.56.1 (lab host, Mosquitto 2.0.22 in Docker).
Scope: lab ports on the host-only network only.

## Audit results

| Test                    | Tool                       | Observed result                                                               | Evidence                                                       |
| ----------------------- | -------------------------- | ----------------------------------------------------------------------------- | -------------------------------------------------------------- |
| Host discovery          | Nmap -sn                   | 3 hosts: .1 (host), .100 (VirtualBox DHCP), .101 (Kali)                       | kali/01-discovery.\*                                           |
| Exposed TCP ports       | Nmap -p-                   | 2 open (1883, 9001), 65533 filtered, scan 65.8 s                              | kali/06-all-ports.\*                                           |
| Port 8883               | Nmap                       | filtered (no TLS listener, host firewall drops)                               | kali/02a-port-states.\*                                        |
| Service on 1883         | Nmap -sV                   | identified as mqtt; no version from banner                                    | kali/02b-lab-services.\*                                       |
| Service on 9001         | Nmap -sV                   | not identified (guessed tor-orport); answers HTTP 403 to non-WebSocket probes | kali/02b-lab-services.\*                                       |
| Broker version          | mosquitto_sub, Nmap script | version 2.0.22 read without credentials                                       | kali/05-sys-version.txt, kali/04-mqtt-subscribe.\*             |
| Broker internals        | mosquitto_sub $SYS/#       | statistics, uptime, client counts readable anonymously                        | kali/05-sys-topics.txt                                         |
| Application data        | mosquitto_sub, Nmap script | telemetry of ESP32-01 read without credentials                                | kali/07-anonymous-iot-sub.txt, kali/04b-mqtt-subscribe-live.\* |
| Credentials on the wire | Wireshark / tshark         | admin/admin visible in clear text in the Connect packet (frame 87)            | vulnerable-mqtt-clear.pcapng, mqtt-summary.txt, screenshots    |
| Telemetry on the wire   | Wireshark                  | topics and JSON payloads readable                                             | vulnerable-mqtt-clear.pcapng, screenshots                      |
| Access matrix           | mqtt_tests.sh              | T1, T2, T4, T5 received; T3 (wrong password) refused; T6 readable             | kali/08-access-tests.txt                                       |
| Forged telemetry        | mosquitto_pub + subscriber | seq=999, 99.9 accepted as valid, 0 invalid                                    | spoof-test.csv                                                 |

## Updated inventory of weaknesses

| ID  | Weakness                                                              | Status after audit                                     |
| --- | --------------------------------------------------------------------- | ------------------------------------------------------ |
| W1  | Plain MQTT, no TLS                                                    | Observed: credentials and payloads readable in capture |
| W2  | Anonymous connections accepted                                        | Observed: T1, T2, T5                                   |
| W3  | Weak account admin/admin                                              | Observed: T4, and credentials sniffed in clear text    |
| W4  | No per-identity restriction on topics (any client reads and writes #) | Observed: T2, T5 (no per-device accounts exist yet)    |
| W5  | Unneeded WebSocket listener on 9001                                   | Observed: open, answers HTTP                           |
| W6  | passwd/acl.conf permissions (container)                               | Observed in Phase 2 (broker startup warnings)          |
| W7  | $SYS readable anonymously                                             | Observed: T6, 05-sys-topics.txt                        |
| W8  | No logical segmentation                                               | Not yet assessed                                       |
| W9  | Broker version disclosed to anonymous clients                         | Observed (2.0.22)                                      |
| W10 | No message authenticity/integrity: forged telemetry accepted          | Observed (spoof test)                                  |

## Limits and notes

- Legitimate clients run on the same PC as the broker, so their traffic stays on
  loopback; the host-only capture shows Kali's traffic only.
- A first Nmap scan with -sV -sC on three ports ran 15 minutes without output and
  was interrupted (kept as INTERRUPTED-\*); replaced by staged scans with
  --max-retries 1. A top-1000 scan was also interrupted.
- The Kali clock was off by up to one hour before NTP sync (about 11:06 EST);
  timestamps before that in Kali outputs are unreliable.
- The "retained messages count: 51" value in $SYS was not interpreted (likely the
  broker's own $SYS topics) and is not claimed as a finding.
- Indicator for Phase 7: exposed TCP ports before hardening = 2.
