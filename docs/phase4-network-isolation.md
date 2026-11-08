# Phase 4: network isolation and transposition to physical VLANs

| Lab element                         | Docker network                    | Physical equivalent                                                   |
| ----------------------------------- | --------------------------------- | --------------------------------------------------------------------- |
| Device containers (simulated ESP32) | lab-devices (internal)            | IoT VLAN, no internet, no lateral traffic                             |
| Application containers (dashboard)  | lab-apps (internal)               | Applications VLAN                                                     |
| Broker                              | lab-devices + lab-apps + lab-edge | Server in a services segment, the only host reachable from both VLANs |
| Published port 8883                 | lab-edge                          | Firewall rule from the access/management segment to the broker        |

Proposed firewall policy on a physical infrastructure (default deny between VLANs):

- IoT VLAN -> broker: TCP/8883 only.
- Applications VLAN -> broker: TCP/8883 only.
- IoT VLAN <-> Applications VLAN: no direct traffic.
- IoT VLAN and Applications VLAN -> internet: denied, except an update path
  explicitly allowed to a patch server.
- Administration: separate management VLAN, source-restricted access to the broker host.
- Audit machine (Kali): allowed only during planned test windows.

Limits of the simulation: a Docker bridge network is not an 802.1Q VLAN; there is
no switch, no inter-VLAN routing and no stateful firewall between segments; the
clients running directly on the Windows host and the Kali VM reach the broker
through the published port, not through the internal networks; test containers
run as root.
