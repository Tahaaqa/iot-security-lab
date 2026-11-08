# Phase 4: countermeasures applied to the weaknesses of Phase 3

| ID  | Weakness (vulnerable architecture)              | Countermeasure                                                                                                                                                        | Observed in Phase 4 tests                                                        |
| --- | ----------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------- |
| W1  | Plain MQTT, no TLS                              | TLS listener on 8883 only, lab CA, EC P-256 server certificate with SAN                                                                                               | TLS 1.3 negotiated, chain and name verified; plain MQTT on 8883 refused          |
| W2  | Anonymous access                                | allow_anonymous false, require_certificate true                                                                                                                       | Client without certificate refused (broker: peer did not return a certificate)   |
| W3  | Weak admin/admin account                        | No password accounts: identity = client certificate CN                                                                                                                | Self-signed certificate claiming CN esp32-01 refused (certificate verify failed) |
| W4  | Any client can read/write #                     | acl.conf per identity (esp32-01, dashboard, admin)                                                                                                                    | 4 forbidden publishes denied, read tests R1-R7 all as designed                   |
| W5  | Unneeded WebSocket listener 9001 and plain 1883 | Listeners removed, only 8883 published, bound to 127.0.0.1 and 192.168.56.1                                                                                           | 1883 and 9001 time out from Kali                                                 |
| W6  | Config files world-readable                     | Files copied into a Docker volume owned by 1883:1883, mode 0600; non-root user, read-only filesystem, capabilities dropped, no-new-privileges, pids and memory limits | Verified with id, touch, docker inspect                                          |
| W7  | $SYS readable by anyone                         | sys_interval 0 and no read right on $SYS in the ACL                                                                                                                   | R7: 0 $SYS messages received                                                     |
| W8  | No segmentation                                 | Networks lab-devices and lab-apps (internal), lab-edge for the published port                                                                                         | Isolation tests I1-I6 and control C1                                             |
| W9  | Broker version disclosed                        | Version was exposed through $SYS; $SYS is now disabled and unreadable                                                                                                 | To be re-checked from outside in Phase 6 (banner, TLS handshake)                 |
| W10 | Forged telemetry accepted                       | Mutual TLS and per-device write rights                                                                                                                                | Forgery attempts by other identities denied (P3, P4); residual risk below        |

Residual risks and limits:

- A device whose certificate and private key are stolen can still publish valid-looking
  data on its own topics. The messages are not signed at application level.
- No certificate revocation (CRL/OCSP) in the lab; certificates are valid one year.
- A subscription to a forbidden filter is acknowledged by the broker; enforcement happens
  at delivery (verified by acl_read_tests.py). Not an explicit refusal.
- The test containers run as root; Docker networks are not 802.1Q VLANs.
- Docker image pinned to 2.0.22, no automated update process.
