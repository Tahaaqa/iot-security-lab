#!/usr/bin/env python3
"""ACL test matrix for the secure broker (mutual TLS, MQTT v5). LAB USE ONLY."""
import argparse
import threading
import time

import paho.mqtt.client as mqtt

CERTS = "secure/certs"


def new_client(identity, host, port, tag):
    c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2,
                    client_id=f"acltest-{tag}-{identity}", protocol=mqtt.MQTTv5)
    c.tls_set(ca_certs=f"{CERTS}/ca.crt",
              certfile=f"{CERTS}/clients/{identity}.crt",
              keyfile=f"{CERTS}/clients/{identity}.key")
    connected = threading.Event()
    c.on_connect = lambda cl, ud, fl, rc, pr: connected.set() if not rc.is_failure else None
    c.connect(host, port, keepalive=30)
    c.loop_start()
    if not connected.wait(5):
        raise RuntimeError(f"{identity}: connection failed")
    return c


class Listener:
    """Legitimate client that records every message it receives."""

    def __init__(self, identity, filters, host, port):
        self.messages = []
        self.client = new_client(identity, host, port, "listen")
        self.client.on_message = lambda cl, ud, m: self.messages.append(m.payload.decode())
        self.client.subscribe([(f, 1) for f in filters])
        time.sleep(1)

    def stop(self):
        self.client.loop_stop()
        self.client.disconnect()


def try_subscribe(identity, topic_filter, host, port):
    c = new_client(identity, host, port, "sub")
    done, result = threading.Event(), {}

    def on_sub(cl, ud, mid, rcs, pr):
        result["rc"] = rcs[0]
        done.set()

    c.on_subscribe = on_sub
    c.subscribe(topic_filter, qos=1)
    done.wait(5)
    c.loop_stop()
    c.disconnect()
    rc = result.get("rc")
    if rc is None:
        return "NO ANSWER"
    return f"DENIED ({rc})" if rc.is_failure else "GRANTED"


def try_publish(identity, topic, payload, host, port):
    c = new_client(identity, host, port, "pub")
    done, result = threading.Event(), {}

    def on_pub(cl, ud, mid, rc, pr):
        result["rc"] = rc
        done.set()

    c.on_publish = on_pub
    c.publish(topic, payload, qos=1)
    done.wait(5)
    c.loop_stop()
    c.disconnect()
    rc = result.get("rc")
    if rc is None:
        return "NO ANSWER"
    return f"DENIED ({rc})" if rc.is_failure else "ACCEPTED"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default="localhost")
    ap.add_argument("--port", type=int, default=8883)
    a = ap.parse_args()
    h, p = a.host, a.port
    print(f"=== ACL tests: {h}:{p} - {time.strftime('%Y-%m-%d %H:%M:%S')} ===")

    dash = Listener("dashboard", ["iot/+/temperature", "iot/+/humidity"], h, p)
    dev = Listener("esp32-01", ["iot/esp32-01/command"], h, p)

    pub_tests = [
        ("P1 esp32-01 publishes iot/esp32-01/temperature", "esp32-01", "iot/esp32-01/temperature", dash),
        ("P2 esp32-01 publishes iot/esp32-01/humidity", "esp32-01", "iot/esp32-01/humidity", dash),
        ("P3 esp32-01 publishes iot/esp32-02/temperature", "esp32-01", "iot/esp32-02/temperature", dash),
        ("P4 dashboard publishes iot/esp32-01/temperature", "dashboard", "iot/esp32-01/temperature", dash),
        ("P5 admin publishes iot/esp32-01/command", "admin", "iot/esp32-01/command", dev),
        ("P6 dashboard publishes iot/esp32-01/command", "dashboard", "iot/esp32-01/command", dev),
        ("P7 esp32-01 publishes iot/esp32-01/command", "esp32-01", "iot/esp32-01/command", dev),
    ]
    for i, (label, ident, topic, listener) in enumerate(pub_tests, 1):
        marker = f"acltest-{i}-{int(time.time())}"
        verdict = try_publish(ident, topic, marker, h, p)
        time.sleep(1)
        delivered = "DELIVERED" if any(marker in m for m in listener.messages) else "NOT DELIVERED"
        print(f"{label:<52} broker: {verdict:<30} {delivered}")

    sub_tests = [
        ("S1 dashboard subscribes iot/+/temperature", "dashboard", "iot/+/temperature"),
        ("S2 dashboard subscribes iot/+/humidity", "dashboard", "iot/+/humidity"),
        ("S3 esp32-01 subscribes iot/esp32-02/#", "esp32-01", "iot/esp32-02/#"),
        ("S4 esp32-01 subscribes iot/esp32-01/command", "esp32-01", "iot/esp32-01/command"),
        ("S5 dashboard subscribes #", "dashboard", "#"),
        ("S6 dashboard subscribes $SYS/#", "dashboard", "$SYS/#"),
        ("S7 admin subscribes iot/+/temperature", "admin", "iot/+/temperature"),
    ]
    for label, ident, filt in sub_tests:
        print(f"{label:<52} broker: {try_subscribe(ident, filt, h, p)}")

    dash.stop()
    dev.stop()


if __name__ == "__main__":
    main()