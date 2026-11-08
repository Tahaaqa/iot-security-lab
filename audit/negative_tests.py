#!/usr/bin/env python3
"""Negative tests with client-side materials (secure broker). LAB USE ONLY."""
import argparse
import threading
import time

import paho.mqtt.client as mqtt

CERTS = "secure/certs"
CA = f"{CERTS}/ca.crt"


def attempt(certfile=None, keyfile=None, username=None, password=None,
            publish_topic=None, host="localhost", port=8883):
    c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2,
                    client_id=f"neg-{time.time_ns() % 10**8}", protocol=mqtt.MQTTv5)
    if username:
        c.username_pw_set(username, password)
    connected = threading.Event()
    info = {}

    def on_connect(cl, ud, fl, rc, pr):
        info["connack"] = str(rc)
        if not rc.is_failure:
            connected.set()

    def on_publish(cl, ud, mid, rc, pr):
        info["pub"] = rc
        info["pub_done"] = True

    c.on_connect = on_connect
    c.on_publish = on_publish
    try:
        c.tls_set(ca_certs=CA, certfile=certfile, keyfile=keyfile)
        c.connect(host, port, keepalive=10)
    except Exception as e:
        return f"REFUSED at connect ({type(e).__name__})"
    c.loop_start()
    try:
        if not connected.wait(6):
            return f"REFUSED (no CONNACK: {info.get('connack', 'connection closed')})"
        if publish_topic:
            c.publish(publish_topic, "neg-test", qos=1)
            t0 = time.time()
            while "pub_done" not in info and time.time() - t0 < 5:
                time.sleep(0.1)
            rc = info.get("pub")
            if rc is None:
                verdict = "no answer"
            else:
                verdict = f"DENIED ({rc})" if rc.is_failure else "ACCEPTED"
            return f"CONNECTED, publish {publish_topic}: {verdict}"
        return "CONNECTED"
    finally:
        c.loop_stop()
        c.disconnect()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default="localhost")
    ap.add_argument("--port", type=int, default=8883)
    a = ap.parse_args()
    print(f"=== Negative tests (Windows): {a.host}:{a.port} - {time.strftime('%Y-%m-%d %H:%M:%S')} ===")
    tests = [
        ("C1 CONTROL legitimate esp32-01 certificate",
         dict(certfile=f"{CERTS}/clients/esp32-01.crt", keyfile=f"{CERTS}/clients/esp32-01.key"),
         "CONNECTED"),
        ("N6 expired certificate issued by the lab CA",
         dict(certfile=f"{CERTS}/negative/expired.crt", keyfile=f"{CERTS}/negative/expired.key"),
         "REFUSED"),
        ("N7 server certificate reused as client certificate",
         dict(certfile=f"{CERTS}/server.crt", keyfile=f"{CERTS}/server.key"),
         "REFUSED"),
        ("N8 valid dashboard cert + spoofed username admin/admin",
         dict(certfile=f"{CERTS}/clients/dashboard.crt", keyfile=f"{CERTS}/clients/dashboard.key",
              username="admin", password="admin", publish_topic="iot/esp32-01/command"),
         "DENIED"),
    ]
    for label, kwargs, expect in tests:
        result = attempt(host=a.host, port=a.port, **kwargs)
        verdict = "OK" if expect in result else "MISMATCH"
        print(f"{label}\n    observed: {result}\n    expected: {expect}  -> {verdict}")


if __name__ == "__main__":
    main()