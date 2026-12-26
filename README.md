# IoT Security Lab — Auditing and Hardening an MQTT Infrastructure

A hands-on virtual lab that builds an MQTT-based IoT system three times: once as a
working baseline, once with deliberate weaknesses, and once hardened. It then
attacks and audits each version.
A simulated ESP32 sends telemetry to an Eclipse Mosquitto broker. A Kali Linux VM
acts as the attacker and auditor. Every claim is backed by captured evidence
(logs, Nmap scans, CSV runs).

> **Lab use only.** The vulnerable architecture is insecure on purpose. Run it only
> on an isolated network, on systems you own or are authorized to test.

## Architectures

| Folder        | Phase | Description |
| ------------- | ----- | ----------- |
| `reference/`  | 1     | Working baseline: Mosquitto on 1883, anonymous access allowed |
| `vulnerable/` | 2–3   | Deliberately weak: plain MQTT + WebSocket 9001, `admin/admin` account, permissive ACL, `$SYS` exposed, no segmentation |
| `secure/`     | 4–6   | Hardened: TLS 1.2/1.3 only, mutual TLS (client cert CN = identity), per-identity ACL, hardened container, segmented Docker networks |

### Security controls in the secure architecture

- **Transport:** a single TLS listener on 8883, signed by a private lab CA (EC P-256 certificates with SAN).
- **Authentication:** `require_certificate true` with `use_identity_as_username`. There are no password accounts and anonymous access is off.
- **Authorization:** `acl.conf` grants each identity (`esp32-01`, `dashboard`, `admin`) only the topics it needs. Everything else is denied.
- **Broker hardening:** `$SYS` is disabled, `max_packet_size 4096` and `max_connections 20` are set, and zero-length client IDs are refused.
- **Container hardening:** the broker runs as non-root (1883) on a read-only filesystem with `cap_drop: ALL` and `no-new-privileges`, plus PID and memory limits. Its config and keys sit in a volume with mode `0600`.
- **Segmentation:** separate internal networks `lab-devices` and `lab-apps`, plus `lab-edge` for the published port. The port is bound only to localhost and the host-only adapter.

The mapping of each weakness to its countermeasure is in
[`docs/phase4-countermeasures.md`](docs/phase4-countermeasures.md).

## Repository layout

```
reference/   vulnerable/   secure/     Docker Compose + Mosquitto configs per architecture
secure/pki/                            PowerShell scripts generating the CA, server and client certs
src/                                   Simulated ESP32 publisher, subscriber, live web dashboard
audit/                                 Audit and test scripts (ACL, isolation, negative tests, probes)
docs/                                  Per-phase write-ups and architecture diagrams
evidence/                              Raw evidence per phase (logs, Nmap output, CSV runs)
rapport/                               Final report (French): .docx, PDF, figures, generator script
presentation/                          Slide deck and its generator script
```

## Quick start

Requirements: Docker Desktop, Python 3.12, PowerShell (the scripts were written on
Windows 11). The Kali VM uses a VirtualBox host-only network (`192.168.56.1`).

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 1. Reference broker

```powershell
docker compose -f reference/docker-compose.yml up -d
python src/subscriber.py --host localhost --port 1883
python src/publisher.py  --host localhost --port 1883 --count 30
```

### 2. Vulnerable broker

See [`vulnerable/README.md`](vulnerable/README.md). It explains how to recreate the
weak `passwd` file, which is not versioned.

### 3. Secure broker

```powershell
# Generate the PKI (OpenSSL runs in a container; keys stay local and are gitignored)
.\secure\pki\gen-ca-server.ps1
.\secure\pki\gen-clients.ps1
# Copy the config and certificates into a locked-down Docker volume, then start
.\secure\provision.ps1
docker compose -f secure/docker-compose.yml up -d

python src/publisher.py --host localhost --port 8883 --device-id esp32-01 `
  --cafile secure\certs\ca.crt `
  --certfile secure\certs\clients\esp32-01.crt --keyfile secure\certs\clients\esp32-01.key
```

### Live dashboard

`src/dashboard.py` is an MQTT subscriber that also serves a local web page on
`http://127.0.0.1:8080`. It uses only the standard library and paho-mqtt. See
[`src/dashboard_README.md`](src/dashboard_README.md).

## Lab phases

1. **Reference:** build and validate the baseline. See [`docs/phase1-validation.md`](docs/phase1-validation.md).
2. **Vulnerable architecture:** list the weaknesses. See [`docs/phase2-weakness-inventory.md`](docs/phase2-weakness-inventory.md).
3. **Audit from Kali:** scanning, sniffing, anonymous access and forged telemetry. See [`docs/phase3-audit-results.md`](docs/phase3-audit-results.md).
4. **Hardening:** countermeasures and network isolation. See [`docs/phase4-countermeasures.md`](docs/phase4-countermeasures.md) and [`docs/phase4-network-isolation.md`](docs/phase4-network-isolation.md).
5. **Validation:** positive and negative tests of the secure architecture. See [`docs/phase5-validation.md`](docs/phase5-validation.md).
6. **Re-audit:** the Kali audit is replayed against the secure architecture. Results are in [`evidence/phase6-audit-secure/`](evidence/phase6-audit-secure/).

## Known residual risks

- If a device's certificate and key are stolen, an attacker can still publish valid-looking data on that device's topics. Messages are not signed at the application level.
- The lab has no certificate revocation (CRL/OCSP).
- Subscriptions to forbidden topics are acknowledged by the broker. The ACL is enforced when messages are delivered.
- Docker networks are not 802.1Q VLANs.

## Stack

Eclipse Mosquitto 2.0.22 · Python 3.12 / paho-mqtt 2.2.0 · OpenSSL (EC P-256) ·
Docker Desktop (WSL2) · Kali Linux (Nmap, mosquitto-clients, OpenSSL)
