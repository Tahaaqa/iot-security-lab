# Phase 5: functional validation of the secure architecture

Date: 2026-11-08. Environment: Windows 11, Docker Desktop (WSL2), Mosquitto 2.0.22
(image eclipse-mosquitto@sha256:81a6193ae693942a3231cd3ac52875b02b7e3a19da671b2fb4b55cc874c5b279),
PKI generated with OpenSSL 3.5.9 (EC P-256), clients Python 3.12.4 with paho-mqtt 2.2.0.
Audit machine: Kali VM (OpenSSL 3.6.5, Nmap 7.991, mosquitto clients 2.1.2).

## Functional tests (legitimate clients)

| Test                                   | Expected                     | Observed                                                                                                                           | Evidence                                             |
| -------------------------------------- | ---------------------------- | ---------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------- |
| Connection with a valid certificate    | Accepted                     | esp32-01 and dashboard connected; broker log shows the CN as username                                                              | broker-secure.log, negative-windows.txt (control C1) |
| Server certificate verification        | Chain and name verified      | Clients verified chain and name (localhost, 127.0.0.1, mosquitto-lab). From Kali: Verification OK, TLS 1.3, TLS_AES_256_GCM_SHA384 | kali/01-server-cert-check.txt                        |
| Legitimate publication                 | Succeeds                     | 2 runs x 30 cycles x 2 topics: 60 OK and 0 NOT CONFIRMED per run                                                                   | publisher-run1.log, publisher-run2.log               |
| Reception by the authorized subscriber | Succeeds                     | 30/30 per metric, rate 100.0%, 0 invalid, per run; series identical to the reference architecture (no difference, 60 rows each)    | subscriber-run\*.log, run1.csv, run2.csv             |
| Repeated transmission                  | Continues                    | 2 runs of 30 cycles                                                                                                                | idem                                                 |
| Broker logs                            | Events visible               | Connections with user identity, no Denied during legitimate traffic                                                                | broker-secure.log                                    |
| Segmented operation                    | Works across Docker segments | Device container (lab-devices) to dashboard container (lab-apps) through the broker only                                           | Phase 4 evidence: isolation-tests.txt                |
| TLS parameters                         | Only strong protocols        | TLS 1.2 and 1.3 only, all suites graded A by Nmap; 4 CBC suites remain in TLS 1.2                                                  | kali/02-tls-params.nmap                              |

## Negative tests

| Test                             | Expected | Observed                                                                                                                                                                                                                                                                  | Evidence                                                       |
| -------------------------------- | -------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------- |
| Invalid or untrusted certificate | Refused  | Self-signed (N3), certificate from a rogue CA (N4), expired certificate from the lab CA (N6: certificate has expired), server certificate used as client certificate (N7: unsuitable certificate purpose): all refused. Client without the lab CA refuses the broker (N2) | negative-windows.txt, why-N6-N7.txt, kali/03-negative-kali.txt |
| Unauthenticated client           | Refused  | No certificate (N1) refused: peer did not return a certificate. Plain MQTT on 8883 (N5) refused                                                                                                                                                                           | kali/03-negative-kali.txt, broker-secure-final.log             |
| Incorrect credentials            | Refused  | Not applicable: authentication uses certificates, no password. A username and password sent with a valid certificate are ignored: the broker used the certificate CN (dashboard) and denied the publish to the admin topic (N8)                                           | negative-windows.txt                                           |
| Publication outside the ACL      | Refused  | 4 forbidden publishes denied (Not authorized, not delivered): P3, P4, P6, P7                                                                                                                                                                                              | evidence/phase4-secure-build/acl-hardened.txt                  |
| Subscription outside the ACL     | Refused  | Differs from the roadmap expectation: the broker acknowledges the subscription but delivers nothing the identity may not read (R2, R3, R4, R6, R7 as designed)                                                                                                            | evidence/phase4-secure-build/acl-read-hardened.txt             |

## Limits and notes

- Kali has no legitimate certificate, so the positive control for the negative tests is
  run from Windows (C1); the Kali results are refusals only.
- Broker log lines cannot be attributed one-to-one to each Kali test (same-second
  bursts, automatic retries); the proof is the absence of accepted connections.
- The first dashboard attempt of run 1 was aborted (variable not defined), which
  explains one extra connection in the broker log.
- Docker Desktop opens a TCP connection at each broker start that closes before the
  TLS handshake (logged as "unexpected eof"); not an attack.
- Behavior of denied publishes for MQTT 3.1.1 clients was not tested.
- Test containers run as root; Docker networks are not 802.1Q VLANs.

## Checkpoint

The secure architecture works for legitimate clients and refuses the unauthorized
accesses tested, so the final audit (Phase 6) can start.
