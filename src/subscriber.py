#!/usr/bin/env python3
"""MQTT subscriber: validates telemetry messages and computes the reception rate."""
import argparse
import csv
import json
import sys
import threading
import time
from datetime import datetime

import paho.mqtt.client as mqtt


def parse_args():
    p = argparse.ArgumentParser(description="MQTT telemetry subscriber")
    p.add_argument("--host", default="localhost")
    p.add_argument("--port", type=int, default=1883)
    p.add_argument("--client-id", default="subscriber-01")
    p.add_argument("--topic", action="append", help="topic filter (repeatable)")
    p.add_argument("--qos", type=int, default=1, choices=[0, 1, 2])
    p.add_argument("--idle-timeout", type=float, default=0,
                   help="stop after N seconds without messages (0 = never)")
    p.add_argument("--csv", help="write received messages to this CSV file")
    p.add_argument("--username")
    p.add_argument("--password")
    p.add_argument("--cafile", help="CA certificate used to verify the broker (enables TLS)")
    p.add_argument("--certfile", help="client certificate (mutual TLS)")
    p.add_argument("--keyfile", help="client private key (mutual TLS)")
    return p.parse_args()


def main():
    args = parse_args()
    topics = args.topic or ["iot/+/temperature", "iot/+/humidity"]
    stats = {}  # (device_id, metric) -> set of received seq numbers
    state = {"invalid": 0, "last_rx": time.time()}

    csv_file = csv_writer = None
    if args.csv:
        csv_file = open(args.csv, "w", newline="", encoding="utf-8")
        csv_writer = csv.writer(csv_file)
        csv_writer.writerow(["rx_time", "topic", "device_id", "seq",
                             "metric", "value", "msg_timestamp"])

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=args.client_id)
    if args.username:
        client.username_pw_set(args.username, args.password)
    if args.cafile:
        client.tls_set(ca_certs=args.cafile, certfile=args.certfile, keyfile=args.keyfile)
    def on_connect(client, userdata, flags, reason_code, properties):
        if reason_code.is_failure:
            print(f"[!] Connection refused: {reason_code}")
            return
        print(f"[+] Connected to {args.host}:{args.port} as {args.client_id}")
        client.subscribe([(t, args.qos) for t in topics])
        print(f"[+] Subscribed to: {', '.join(topics)}")

    def on_message(client, userdata, msg):
        state["last_rx"] = time.time()
        metric = msg.topic.split("/")[-1]
        try:
            data = json.loads(msg.payload.decode("utf-8"))
            device_id = data["device_id"]
            seq = int(data["seq"])
            value = float(data[metric])
            ts = data["timestamp"]
        except (ValueError, KeyError, TypeError) as e:
            state["invalid"] += 1
            print(f"[!] Invalid message on {msg.topic}: {e!r}")
            return
        stats.setdefault((device_id, metric), set()).add(seq)
        rx = datetime.now().isoformat(timespec="seconds")
        print(f"[{rx}] {msg.topic} seq={seq} {metric}={value}")
        if csv_writer:
            csv_writer.writerow([rx, msg.topic, device_id, seq, metric, value, ts])
            csv_file.flush()

    client.on_connect = on_connect
    client.on_message = on_message

    try:
        client.connect(args.host, args.port, keepalive=60)
    except OSError as e:
        print(f"[!] Cannot reach broker {args.host}:{args.port}: {e}")
        sys.exit(1)

    client.loop_start()
    try:
        while True:
            time.sleep(0.2)
            if args.idle_timeout and time.time() - state["last_rx"] > args.idle_timeout:
                print(f"[*] No message for {args.idle_timeout}s, stopping")
                break
    except KeyboardInterrupt:
        print("\n[*] Stopped by user")
    finally:
        client.loop_stop()
        client.disconnect()
        if csv_file:
            csv_file.close()

    print("\n=== Summary ===")
    if not stats:
        print("No valid message received.")
    for (device_id, metric), seqs in sorted(stats.items()):
        expected = max(seqs) - min(seqs) + 1
        rate = 100 * len(seqs) / expected
        print(f"{device_id} / {metric}: received={len(seqs)} "
              f"expected={expected} (seq {min(seqs)}..{max(seqs)}) rate={rate:.1f}%")
    print(f"Invalid messages: {state['invalid']}")


if __name__ == "__main__":
    main()