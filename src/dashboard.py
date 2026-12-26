#!/usr/bin/env python3
"""Live web dashboard: MQTT subscriber + local HTTP server (http://127.0.0.1:8080).

Every value shown comes from messages received from the broker or from the live
connection state. No sample, mock or random data is generated anywhere.
"""
import argparse
import csv
import io
import json
import os
import ssl
import sys
import threading
import time
import urllib.request
from collections import deque
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import paho.mqtt.client as mqtt

CSV_HEADER = ["rx_time", "topic", "device_id", "seq", "metric", "value", "msg_timestamp"]
CHART_POINTS = 60
TABLE_ROWS = 15


def parse_args():
    p = argparse.ArgumentParser(description="MQTT telemetry live web dashboard")
    p.add_argument("--host", default="localhost")
    p.add_argument("--port", type=int, default=1883)
    p.add_argument("--client-id", default="dashboard")
    p.add_argument("--topic", action="append", help="topic filter (repeatable)")
    p.add_argument("--qos", type=int, default=1, choices=[0, 1, 2])
    p.add_argument("--csv", help="append every valid message to this CSV file")
    p.add_argument("--username")
    p.add_argument("--password")
    p.add_argument("--cafile", help="CA certificate used to verify the broker (enables TLS)")
    p.add_argument("--certfile", help="client certificate (mutual TLS)")
    p.add_argument("--keyfile", help="client private key (mutual TLS)")
    p.add_argument("--web-port", type=int, default=8080, help="dashboard HTTP port (bound to 127.0.0.1)")
    p.add_argument("--no-mqtt", action="store_true",
                   help="self-test: start the HTTP server only, fetch / and /api/state once, then exit")
    return p.parse_args()


def cert_identity(certfile):
    """Return the CN of a PEM certificate (public part only), or the file name as fallback."""
    if not certfile:
        return None
    name = os.path.basename(certfile)
    try:
        # Stdlib decoder (private helper of the ssl module); reads only the public certificate.
        decoded = ssl._ssl._test_decode_cert(certfile)
        for rdn in decoded.get("subject", ()):
            for key, value in rdn:
                if key == "commonName":
                    return {"cn": value, "source": "CN du certificat " + name}
    except Exception:
        pass
    return {"cn": None, "source": "fichier " + name + " (CN non lisible)"}


class State:
    """Thread-safe in-memory state shared by the MQTT thread and the HTTP server."""

    def __init__(self, args):
        self.lock = threading.Lock()
        self.args = args
        self.status = "Déconnecté"
        self.status_detail = "connexion non encore établie"
        self.tls = {"active": bool(args.cafile), "version": None, "cipher": None,
                    "identity": cert_identity(args.certfile) if args.cafile else None}
        self.connected_since = None
        self.reset()

    def reset(self):
        self.received = 0
        self.invalid = 0
        self.last_invalid = None
        self.last_rx_epoch = None
        self.seqs = {}  # (device_id, metric) -> set of seq
        self.series = {"temperature": deque(maxlen=CHART_POINTS),
                       "humidity": deque(maxlen=CHART_POINTS)}
        self.recent = deque(maxlen=TABLE_ROWS)
        self.all_rows = []  # every valid message, for CSV export

    def snapshot(self):
        with self.lock:
            rates = []
            for (device_id, metric), seqs in sorted(self.seqs.items()):
                expected = max(seqs) - min(seqs) + 1
                rates.append({"device_id": device_id, "metric": metric,
                              "received": len(seqs), "expected": expected,
                              "seq_min": min(seqs), "seq_max": max(seqs),
                              "rate": round(100 * len(seqs) / expected, 1)})
            since = None if self.last_rx_epoch is None else round(time.time() - self.last_rx_epoch, 1)
            return {
                "broker": f"{self.args.host}:{self.args.port}",
                "client_id": self.args.client_id,
                "mqtt_enabled": not self.args.no_mqtt,
                "status": self.status,
                "status_detail": self.status_detail,
                "connected_since": self.connected_since,
                "tls": self.tls,
                "received": self.received,
                "invalid": self.invalid,
                "last_invalid": self.last_invalid,
                "seconds_since_last": since,
                "rates": rates,
                "series": {k: list(v) for k, v in self.series.items()},
                "recent": list(self.recent),
                "csv_file": self.args.csv,
            }


def open_csv(path):
    new = not os.path.exists(path) or os.path.getsize(path) == 0
    f = open(path, "a", newline="", encoding="utf-8")
    w = csv.writer(f)
    if new:
        w.writerow(CSV_HEADER)
        f.flush()
    return f, w


def start_mqtt(args, state, csv_out):
    topics = args.topic or ["iot/+/temperature", "iot/+/humidity"]
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=args.client_id)
    if args.username:
        client.username_pw_set(args.username, args.password)
    if args.cafile:
        client.tls_set(ca_certs=args.cafile, certfile=args.certfile, keyfile=args.keyfile)
    client.reconnect_delay_set(min_delay=1, max_delay=30)

    def on_connect(client, userdata, flags, reason_code, properties):
        if reason_code.is_failure:
            with state.lock:
                state.status = "Erreur"
                state.status_detail = f"connexion refusée par le broker : {reason_code}"
            return
        version = cipher = None
        if args.cafile:
            sock = client.socket()
            try:
                version = sock.version()
                c = sock.cipher()
                cipher = c[0] if c else None
            except Exception:
                pass
        with state.lock:
            state.status = "Connecté"
            state.status_detail = f"abonné à : {', '.join(topics)}"
            state.connected_since = datetime.now().isoformat(timespec="seconds")
            state.tls["version"] = version
            state.tls["cipher"] = cipher
        client.subscribe([(t, args.qos) for t in topics])

    def on_disconnect(client, userdata, flags, reason_code, properties):
        with state.lock:
            state.status = "Déconnecté"
            state.status_detail = f"{reason_code} - reconnexion automatique en cours"
            state.connected_since = None
            state.tls["version"] = state.tls["cipher"] = None

    def on_connect_fail(client, userdata):
        with state.lock:
            state.status = "Erreur"
            state.status_detail = (f"impossible de joindre {args.host}:{args.port} "
                                   "(réseau ou poignée de main TLS) - nouvel essai automatique")

    def on_message(client, userdata, msg):
        rx_dt = datetime.now()
        rx = rx_dt.isoformat(timespec="seconds")
        raw = msg.payload.decode("utf-8", errors="replace")
        metric = msg.topic.split("/")[-1]
        try:
            data = json.loads(raw)
            device_id = data["device_id"]
            seq = int(data["seq"])
            value = float(data[metric])
            ts = data["timestamp"]
        except (ValueError, KeyError, TypeError) as e:
            with state.lock:
                state.invalid += 1
                state.last_rx_epoch = time.time()
                state.last_invalid = {"rx_time": rx, "topic": msg.topic, "error": repr(e), "raw": raw}
                state.recent.appendleft({"rx_time": rx, "topic": msg.topic, "device_id": None,
                                         "seq": None, "value": None, "raw": raw, "valid": False})
            return
        row = [rx, msg.topic, device_id, seq, metric, value, ts]
        with state.lock:
            state.received += 1
            state.last_rx_epoch = time.time()
            state.seqs.setdefault((device_id, metric), set()).add(seq)
            if metric in state.series:
                state.series[metric].append({"t": rx_dt.strftime("%H:%M:%S"), "v": value,
                                             "seq": seq, "device_id": device_id})
            state.recent.appendleft({"rx_time": rx, "topic": msg.topic, "device_id": device_id,
                                     "seq": seq, "value": value, "raw": raw, "valid": True})
            state.all_rows.append(row)
            if csv_out:
                csv_out[1].writerow(row)
                csv_out[0].flush()

    client.on_connect = on_connect
    client.on_disconnect = on_disconnect
    client.on_connect_fail = on_connect_fail
    client.on_message = on_message
    client.connect_async(args.host, args.port, keepalive=60)
    client.loop_start()
    return client


def make_handler(state):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, fmt, *a):
            pass  # keep the console quiet

        def _send(self, code, body, ctype, extra=None):
            data = body.encode("utf-8") if isinstance(body, str) else body
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            for k, v in (extra or {}).items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            if self.path == "/":
                self._send(200, PAGE, "text/html; charset=utf-8")
            elif self.path == "/api/state":
                self._send(200, json.dumps(state.snapshot(), ensure_ascii=False),
                           "application/json; charset=utf-8")
            elif self.path == "/api/export.csv":
                buf = io.StringIO()
                w = csv.writer(buf)
                w.writerow(CSV_HEADER)
                with state.lock:
                    w.writerows(state.all_rows)
                name = "dashboard-export-" + datetime.now().strftime("%Y%m%d-%H%M%S") + ".csv"
                self._send(200, buf.getvalue(), "text/csv; charset=utf-8",
                           {"Content-Disposition": f'attachment; filename="{name}"'})
            else:
                self._send(404, "not found", "text/plain; charset=utf-8")

        def do_POST(self):
            if self.path == "/api/reset":
                with state.lock:
                    state.reset()
                self._send(200, '{"ok": true}', "application/json")
            else:
                self._send(404, "not found", "text/plain; charset=utf-8")

    return Handler


PAGE = r"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Tableau de bord IoT - temps réel</title>
<style>
:root{--bg:#f4f5f7;--card:#fff;--ink:#1d232b;--mute:#66707c;--line:#e1e4e8;--t:#d9603b;--h:#2f7fc1;--ok:#2e8b57;--ko:#c0392b;--warn:#b7791f}
@media (prefers-color-scheme:dark){:root{--bg:#15181d;--card:#1e232a;--ink:#e6e9ed;--mute:#9aa3ad;--line:#2e353e;--t:#f08a5d;--h:#5aa9e6;--ok:#4cc38a;--ko:#ef6b5b;--warn:#e0b04a}}
*{box-sizing:border-box}body{margin:0;font:14px/1.45 system-ui,Segoe UI,Roboto,sans-serif;background:var(--bg);color:var(--ink)}
header{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:16px 24px;border-bottom:1px solid var(--line);flex-wrap:wrap}
h1{font-size:18px;margin:0}h2{font-size:13px;text-transform:uppercase;letter-spacing:.05em;color:var(--mute);margin:0 0 10px}
main{padding:20px 24px;display:grid;gap:16px;grid-template-columns:repeat(auto-fit,minmax(320px,1fr))}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:16px}
.wide{grid-column:1/-1}
dl{display:grid;grid-template-columns:max-content 1fr;gap:4px 14px;margin:0}dt{color:var(--mute)}dd{margin:0;word-break:break-all}
.badge{display:inline-block;padding:2px 10px;border-radius:999px;font-weight:600;color:#fff}
.b-ok{background:var(--ok)}.b-ko{background:var(--ko)}.b-off{background:var(--warn)}
.big{font-size:40px;font-weight:700;font-variant-numeric:tabular-nums}.unit{font-size:16px;color:var(--mute);margin-left:4px}
canvas{width:100%;height:220px;display:block}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:12px}
.kpi .v{font-size:24px;font-weight:700;font-variant-numeric:tabular-nums}.kpi .l{color:var(--mute);font-size:12px}
table{width:100%;border-collapse:collapse;font-size:12.5px}th,td{text-align:left;padding:6px 8px;border-bottom:1px solid var(--line);vertical-align:top}
th{color:var(--mute);font-weight:600}td.raw{font-family:ui-monospace,Consolas,monospace;font-size:11.5px;word-break:break-all}
tr.bad td{color:var(--ko)}
button{font:inherit;padding:7px 14px;border-radius:8px;border:1px solid var(--line);background:var(--card);color:var(--ink);cursor:pointer}
button:hover{border-color:var(--mute)}
.wait{color:var(--mute);font-style:italic}.src{color:var(--mute);font-size:12.5px}
</style></head><body>
<header><h1>Tableau de bord IoT - télémétrie en temps réel</h1>
<div><button id="exp">Exporter CSV</button> <button id="rst">Réinitialiser</button></div></header>
<main>
<section class="card"><h2>Connexion</h2><dl id="conn"></dl></section>
<section class="card"><h2>Compteurs</h2><div class="kpis" id="kpis"></div><div id="rates" style="margin-top:12px"></div></section>
<section class="card"><h2>Température</h2><div id="tv" class="big"></div><canvas id="ct"></canvas></section>
<section class="card"><h2>Humidité</h2><div id="hv" class="big"></div><canvas id="ch"></canvas></section>
<section class="card wide"><h2>Derniers messages (15)</h2><div id="tbl"></div></section>
<section class="card wide src"><strong>Source des données :</strong> Données reçues en direct du broker MQTT - aucune donnée simulée dans ce tableau de bord.</section>
</main>
<script>
const WAIT="En attente de données du broker...";
const $=id=>document.getElementById(id);
const esc=s=>String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const css=n=>getComputedStyle(document.documentElement).getPropertyValue(n).trim();

function drawChart(cv,pts,color,unit){
  const dpr=window.devicePixelRatio||1,W=cv.clientWidth,H=cv.clientHeight;
  cv.width=W*dpr;cv.height=H*dpr;const g=cv.getContext("2d");g.scale(dpr,dpr);g.clearRect(0,0,W,H);
  g.font="12px system-ui,sans-serif";g.fillStyle=css("--mute");
  if(!pts.length){g.textAlign="center";g.fillText(WAIT,W/2,H/2);return;}
  const L=48,R=10,T=10,B=34,vs=pts.map(p=>p.v);let lo=Math.min(...vs),hi=Math.max(...vs);
  if(hi-lo<0.5){const m=(hi+lo)/2;lo=m-0.25;hi=m+0.25;}const pad=(hi-lo)*0.1;lo-=pad;hi+=pad;
  const x=i=>L+(pts.length===1?(W-L-R)/2:i*(W-L-R)/(pts.length-1)),y=v=>T+(hi-v)*(H-T-B)/(hi-lo);
  g.strokeStyle=css("--line");g.lineWidth=1;g.textAlign="right";g.textBaseline="middle";
  for(let k=0;k<=4;k++){const v=lo+(hi-lo)*k/4,yy=y(v);g.beginPath();g.moveTo(L,yy);g.lineTo(W-R,yy);g.stroke();g.fillText(v.toFixed(1),L-6,yy);}
  g.textAlign="center";g.textBaseline="top";const step=Math.max(1,Math.ceil(pts.length/5));
  for(let i=0;i<pts.length;i+=step)g.fillText(pts[i].t,x(i),H-B+6);
  g.fillText("heure de réception",(L+W-R)/2,H-14);
  g.save();g.translate(12,(T+H-B)/2);g.rotate(-Math.PI/2);g.fillText(unit,0,-6);g.restore();
  g.strokeStyle=color;g.lineWidth=2;g.beginPath();pts.forEach((p,i)=>i?g.lineTo(x(i),y(p.v)):g.moveTo(x(i),y(p.v)));g.stroke();
  g.fillStyle=color;pts.forEach((p,i)=>{g.beginPath();g.arc(x(i),y(p.v),2.2,0,7);g.fill();});
}

function fmtSince(s){if(s===null)return "-";if(s<60)return s.toFixed(0)+" s";return Math.floor(s/60)+" min "+Math.round(s%60)+" s";}

function render(st){
  const cls=st.status==="Connecté"?"b-ok":st.status==="Erreur"?"b-ko":"b-off";
  const tls=st.tls;let rows=[["Broker",esc(st.broker)],["Client ID",esc(st.client_id)],
    ["Statut",`<span class="badge ${cls}">${esc(st.status)}</span>`],["Détail",esc(st.status_detail)]];
  if(!st.mqtt_enabled)rows.push(["MQTT","désactivé (--no-mqtt, auto-test)"]);
  rows.push(["TLS",tls.active?"actif (TLS demandé via --cafile)":"inactif (MQTT en clair)"]);
  if(tls.active){
    rows.push(["Version TLS",tls.version?esc(tls.version):'<span class="wait">non disponible (pas de session active)</span>']);
    rows.push(["Suite chiffrée",tls.cipher?esc(tls.cipher):'<span class="wait">non disponible (pas de session active)</span>']);
    const id=tls.identity;rows.push(["Identité client",id?(id.cn?esc(id.cn)+' <span class="wait">('+esc(id.source)+")</span>":esc(id.source)):"aucun certificat client"]);
  }
  if(st.connected_since)rows.push(["Connecté depuis",esc(st.connected_since)]);
  $("conn").innerHTML=rows.map(r=>`<dt>${r[0]}</dt><dd>${r[1]}</dd>`).join("");

  $("kpis").innerHTML=[["Messages valides",st.received],["Messages invalides",st.invalid],
    ["Dernier message il y a",fmtSince(st.seconds_since_last)]].map(k=>`<div class="kpi"><div class="v">${esc(k[1])}</div><div class="l">${k[0]}</div></div>`).join("");
  let rh=st.rates.length?`<table><tr><th>Appareil</th><th>Mesure</th><th>Reçus / attendus</th><th>Plage seq</th><th>Taux</th></tr>`+
    st.rates.map(r=>`<tr><td>${esc(r.device_id)}</td><td>${esc(r.metric)}</td><td>${r.received} / ${r.expected}</td><td>${r.seq_min}..${r.seq_max}</td><td><strong>${r.rate.toFixed(1)} %</strong></td></tr>`).join("")+"</table>"
    :`<div class="wait">${WAIT}</div>`;
  if(st.last_invalid)rh+=`<div class="src" style="margin-top:8px">Dernier invalide (${esc(st.last_invalid.rx_time)}, ${esc(st.last_invalid.topic)}) : ${esc(st.last_invalid.error)}</div>`;
  if(st.csv_file)rh+=`<div class="src" style="margin-top:6px">Enregistrement CSV : ${esc(st.csv_file)}</div>`;
  $("rates").innerHTML=rh;

  const T=st.series.temperature,Hs=st.series.humidity;
  $("tv").innerHTML=T.length?T[T.length-1].v.toFixed(1)+'<span class="unit">°C</span>':`<span class="wait" style="font-size:14px;font-weight:400">${WAIT}</span>`;
  $("hv").innerHTML=Hs.length?Hs[Hs.length-1].v.toFixed(1)+'<span class="unit">%</span>':`<span class="wait" style="font-size:14px;font-weight:400">${WAIT}</span>`;
  drawChart($("ct"),T,css("--t"),"°C");drawChart($("ch"),Hs,css("--h"),"% HR");

  $("tbl").innerHTML=st.recent.length?`<table><tr><th>Réception</th><th>Topic</th><th>device_id</th><th>seq</th><th>Valeur</th><th>Payload brut</th></tr>`+
    st.recent.map(m=>`<tr class="${m.valid?"":"bad"}"><td>${esc(m.rx_time.replace("T"," "))}</td><td>${esc(m.topic)}</td><td>${esc(m.device_id??"-")}</td><td>${esc(m.seq??"-")}</td><td>${m.valid?esc(m.value):"invalide"}</td><td class="raw">${esc(m.raw)}</td></tr>`).join("")+"</table>"
    :`<div class="wait">${WAIT}</div>`;
}

let last=null;
async function poll(){
  try{const r=await fetch("/api/state",{cache:"no-store"});last=await r.json();render(last);}
  catch(e){$("conn").innerHTML=`<dt>Statut</dt><dd><span class="badge b-ko">Erreur</span> serveur du tableau de bord injoignable</dd>`;}
}
$("exp").onclick=()=>{location.href="/api/export.csv";};
$("rst").onclick=async()=>{if(confirm("Effacer toutes les données en mémoire ?")){await fetch("/api/reset",{method:"POST"});poll();}};
window.addEventListener("resize",()=>last&&render(last));
poll();setInterval(poll,1000);
</script></body></html>
"""


def self_test(port):
    ok = True
    for path in ("/", "/api/state"):
        with urllib.request.urlopen(f"http://127.0.0.1:{port}{path}", timeout=5) as r:
            body = r.read().decode("utf-8")
            print(f"[self-test] GET {path} -> HTTP {r.status} ({len(body)} bytes)")
            ok &= r.status == 200
            if path == "/api/state":
                st = json.loads(body)
                print(f"[self-test] received={st['received']} invalid={st['invalid']} "
                      f"recent={len(st['recent'])} status={st['status']}")
                ok &= st["received"] == 0 and st["invalid"] == 0 and not st["recent"]
    print("[self-test] OK" if ok else "[self-test] FAILED")
    return ok


def main():
    args = parse_args()
    state = State(args)
    csv_out = open_csv(args.csv) if (args.csv and not args.no_mqtt) else None

    server = ThreadingHTTPServer(("127.0.0.1", args.web_port), make_handler(state))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    print(f"[+] Dashboard on http://127.0.0.1:{args.web_port}")

    if args.no_mqtt:
        with state.lock:
            state.status_detail = "MQTT désactivé (--no-mqtt)"
        ok = self_test(args.web_port)
        server.shutdown()
        sys.exit(0 if ok else 1)

    client = start_mqtt(args, state, csv_out)
    print(f"[+] Connecting to {args.host}:{args.port} (TLS={'on' if args.cafile else 'off'})")
    try:
        while True:
            time.sleep(0.5)
    except KeyboardInterrupt:
        print("\n[*] Stopped by user")
    finally:
        client.loop_stop()
        client.disconnect()
        server.shutdown()
        if csv_out:
            csv_out[0].close()


if __name__ == "__main__":
    main()
