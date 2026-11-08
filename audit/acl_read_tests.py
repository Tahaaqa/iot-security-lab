#!/usr/bin/env python3
"""Read-ACL tests by delivery: an acknowledged subscription is not enough.
Three broad listeners, two legitimate publishers; we record what each listener
actually receives. LAB USE ONLY."""
import argparse
import time

from acl_tests import new_client, try_publish


class Spy:
    def __init__(self, identity, filters, host, port):
        self.received = []  # (topic, payload)
        self.client = new_client(identity, host, port, "spy")
        self.client.on_message = lambda cl, ud, m: self.received.append((m.topic, m.payload.decode()))
        self.client.subscribe([(f, 1) for f in filters])
        time.sleep(1.5)

    def got(self, marker):
        return any(marker in payload for _, payload in self.received)

    def sys_count(self):
        return sum(1 for topic, _ in self.received if topic.startswith("$SYS/"))

    def stop(self):
        self.client.loop_stop()
        self.client.disconnect()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default="localhost")
    ap.add_argument("--port", type=int, default=8883)
    a = ap.parse_args()
    h, p = a.host, a.port
    print(f"=== Read-ACL delivery tests: {h}:{p} - {time.strftime('%Y-%m-%d %H:%M:%S')} ===")

    s_dev = Spy("esp32-01", ["iot/#"], h, p)
    s_adm = Spy("admin", ["iot/#"], h, p)
    s_dash = Spy("dashboard", ["#", "$SYS/#"], h, p)

    m_cmd = f"readtest-command-{int(time.time())}"
    m_tel = f"readtest-telemetry-{int(time.time())}"
    try_publish("admin", "iot/esp32-01/command", m_cmd, h, p)
    try_publish("esp32-01", "iot/esp32-01/temperature", m_tel, h, p)
    time.sleep(2)

    rows = [
        ("R1 esp32-01 (iot/#) receives its command topic", s_dev.got(m_cmd), True),
        ("R2 esp32-01 (iot/#) receives telemetry", s_dev.got(m_tel), False),
        ("R3 admin (iot/#) receives the command", s_adm.got(m_cmd), False),
        ("R4 admin (iot/#) receives telemetry", s_adm.got(m_tel), False),
        ("R5 dashboard (#) receives telemetry", s_dash.got(m_tel), True),
        ("R6 dashboard (#) receives the command", s_dash.got(m_cmd), False),
    ]
    print(f"{'Test':<52} {'observed':<14} {'expected':<14} verdict")
    for label, got, expected in rows:
        obs = "DELIVERED" if got else "NOT DELIVERED"
        exp = "DELIVERED" if expected else "NOT DELIVERED"
        print(f"{label:<52} {obs:<14} {exp:<14} {'OK' if got == expected else 'MISMATCH'}")
    n = s_dash.sys_count()
    print(f"R7 dashboard ($SYS/#) $SYS messages received: {n} (expected: 0) "
          f"{'OK' if n == 0 else 'MISMATCH'}")

    for s in (s_dev, s_adm, s_dash):
        s.stop()


if __name__ == "__main__":
    main()