#!/usr/bin/env python3
"""Simulated ESP32: publishes reproducible telemetry to an MQTT broker."""
import argparse
import json
import math
import random
import sys
import time
from datetime import datetime

import paho.mqtt.client as mqtt


def parse_args():
    p = argparse.ArgumentParser(description="Simulated ESP32 MQTT publisher")
    p.add_argument("--host", default="localhost")
    p.add_argument("--port", type=int, default=1883)
    p.add_argument("--device-id", default="ESP32-01")
    p.add_argument("--interval", type=float, default=2.0, help="seconds between cycles")
    p.add_argument("--count", type=int, default=0, help="number of cycles (0 = infinite)")
    p.add_argument("--seed", type=int, default=42, help="seed for reproducible values")
    p.add_argument("--qos", type=int, default=1, choices=[0, 1, 2])
    p.add_argument("--username")
    p.add_argument("--password")
    p.add_argument("--cafile", help="CA certificate used to verify the broker (enables TLS)")
    p.add_argument("--certfile", help="client certificate (mutual TLS)")
    p.add_argument("--keyfile", help="client private key (mutual TLS)")
    return p.parse_args()


def telemetry(rng, i):
    """Deterministic values for a given seed: slow oscillation + small noise."""
    temperature = 26.0 + 2.0 * math.sin(i / 10) + rng.uniform(-0.3, 0.3)
    humidity = 60.0 + 5.0 * math.cos(i / 15) + rng.uniform(-0.5, 0.5)
    return round(temperature, 1), round(humidity, 1)


def main():
    args = parse_args()
    rng = random.Random(args.seed)
    topic_base = f"iot/{args.device_id.lower()}"

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=args.device_id)
    if args.username:
        client.username_pw_set(args.username, args.password)
    if args.cafile:
        client.tls_set(ca_certs=args.cafile, certfile=args.certfile, keyfile=args.keyfile)
    def on_connect(client, userdata, flags, reason_code, properties):
        if reason_code.is_failure:
            print(f"[!] Connection refused: {reason_code}")
        else:
            print(f"[+] Connected to {args.host}:{args.port} as {args.device_id}")

    def on_disconnect(client, userdata, disconnect_flags, reason_code, properties):
        print(f"[-] Disconnected: {reason_code}")

    client.on_connect = on_connect
    client.on_disconnect = on_disconnect

    try:
        client.connect(args.host, args.port, keepalive=60)
    except OSError as e:
        print(f"[!] Cannot reach broker {args.host}:{args.port}: {e}")
        sys.exit(1)

    client.loop_start()
    seq = 0
    try:
        while args.count == 0 or seq < args.count:
            seq += 1
            temperature, humidity = telemetry(rng, seq)
            ts = datetime.now().isoformat(timespec="seconds")
            for name, value in (("temperature", temperature), ("humidity", humidity)):
                topic = f"{topic_base}/{name}"
                payload = json.dumps({
                    "device_id": args.device_id,
                    "seq": seq,
                    name: value,
                    "timestamp": ts,
                })
                info = client.publish(topic, payload, qos=args.qos)
                info.wait_for_publish(timeout=5)
                status = "OK" if info.is_published() else "NOT CONFIRMED"
                print(f"[{seq:04d}] {status} {topic} {payload}")
            time.sleep(args.interval)
    except KeyboardInterrupt:
        print("\n[*] Stopped by user")
    finally:
        client.loop_stop()
        client.disconnect()


if __name__ == "__main__":
    main()