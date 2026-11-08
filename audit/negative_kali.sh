#!/usr/bin/env bash
# Negative tests from the attacker machine (isolated lab only)
HOST="${1:?usage: $0 <host>}"; PORT=8883
CA=~/audit/ca.crt
W=$(mktemp -d); cd "$W"
echo "=== Negative tests from Kali: $HOST:$PORT - $(date) ==="

run() {
  local label="$1"; shift
  timeout 10 mosquitto_pub -h "$HOST" -p "$PORT" -t iot/esp32-01/temperature -m neg-test "$@" >/dev/null 2>&1
  local rc=$?
  if [ $rc -eq 0 ]; then v="ACCEPTED"; elif [ $rc -eq 124 ]; then v="NO ANSWER (timeout)"; else v="REFUSED"; fi
  printf '%-56s exit=%-3s %s\n' "$label" "$rc" "$v"
}

# attacker-made materials
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes -keyout self.key -out self.crt -subj "/CN=esp32-01" -days 1 2>/dev/null
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes -keyout rogue-ca.key -out rogue-ca.crt -subj "/CN=Rogue CA" -days 7 -addext "basicConstraints=critical,CA:TRUE" 2>/dev/null
openssl req -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes -keyout rogue.key -out rogue.csr -subj "/CN=esp32-01" 2>/dev/null
openssl x509 -req -in rogue.csr -CA rogue-ca.crt -CAkey rogue-ca.key -CAcreateserial -out rogue.crt -days 7 2>/dev/null

run "N1 no client certificate"                          --cafile "$CA"
run "N2 system trust store only (lab CA unknown)"       --capath /etc/ssl/certs
run "N3 self-signed certificate claiming CN esp32-01"   --cafile "$CA" --cert self.crt --key self.key
run "N4 certificate from a rogue CA claiming esp32-01"  --cafile "$CA" --cert rogue.crt --key rogue.key
run "N5 plain MQTT (no TLS) on the TLS port"
