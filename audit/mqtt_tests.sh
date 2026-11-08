#!/usr/bin/env bash
# MQTT authentication / authorization test matrix (isolated lab only)
# Usage: ./mqtt_tests.sh <host> [port]
HOST="${1:?usage: $0 <host> [port]}"
PORT="${2:-1883}"

# roundtrip <label> <topic> <pub_opts> <sub_opts>
# RECEIVED = a subscriber using sub_opts got the message sent with pub_opts.
roundtrip() {
  local label="$1" topic="$2" pub_opts="$3" sub_opts="$4"
  local out; out="$(mktemp)"
  mosquitto_sub -h "$HOST" -p "$PORT" $sub_opts -t "$topic" -C 1 -W 6 > "$out" 2>&1 &
  local pid=$!
  sleep 1.5
  mosquitto_pub -h "$HOST" -p "$PORT" $pub_opts -t "$topic" -m "test-$label" > /dev/null 2>&1
  local rc=$?
  wait "$pid"
  if grep -q "test-$label" "$out"; then r="RECEIVED"; else r="NOT RECEIVED"; fi
  printf '%-48s pub_exit=%-3s %s\n' "$label" "$rc" "$r"
  rm -f "$out"
}

echo "=== MQTT access tests: $HOST:$PORT - $(date) ==="
roundtrip "T1-anonymous-own-topic"        "iot/esp32-01/temperature" ""                    ""
roundtrip "T2-anonymous-other-device"     "iot/esp32-99/temperature" ""                    ""
roundtrip "T3-wrong-password"             "iot/test"                 "-u admin -P wrong"   ""
roundtrip "T4-weak-account-admin-admin"   "iot/test"                 "-u admin -P admin"   ""
roundtrip "T5-unrelated-namespace"        "other/private/secret"     ""                    ""

# T6: can an anonymous client read broker internals?
v=$(mosquitto_sub -h "$HOST" -p "$PORT" -t '$SYS/broker/version' -C 1 -W 5 2>&1)
if [ -n "$v" ]; then r6="READABLE ($v)"; else r6="NOT READABLE"; fi
printf '%-48s %s\n' "T6-anonymous-read-SYS" "$r6"
