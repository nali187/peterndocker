#!/usr/bin/env python3
"""Erzeugt den Node-RED-Lese-Spiegel (Phase 1, NUR LESEN) aus der SSOT.

Quelle:  smarthomemigration/io_mapping.csv   (Klemmenreihenfolge -> Modbus-Adressen)
         smarthomemigration/master_taster.csv (Tasternamen je DI-Paar)
         smarthomemigration/master_aktoren.csv (Funktionsnamen je Ausgang/Sensor)
         smarthomemigration/logic.yaml        (Sensor-Offsets)
Ziel:    nodered/flows/lesespiegel.json  (Erst-Import in Node-RED)
         nodered/flows/lesespiegel_update.json (Update, ohne Config-Nodes)
         nodered/io_tabelle.csv          (Adress-/Namenstabelle zum Pruefen vor Ort)

Aufruf:  python3 tools/gen_lesespiegel.py   (aus dem Repo-Wurzelordner)
Die Ausgabe ist deterministisch (feste Node-IDs): ein erneuter Import ersetzt den Tab.
"""
import csv, hashlib, json, re, sys, unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SSOT = ROOT / "smarthomemigration"
OUT_FLOW = ROOT / "nodered/flows/lesespiegel.json"
OUT_UPDATE = ROOT / "nodered/flows/lesespiegel_update.json"
OUT_TAB = ROOT / "nodered/io_tabelle.csv"

KOPPLER = {
    "Verteiler Wohnung": {"key": "wohnung", "ip": "192.168.0.201", "label": "Wago Wohnung"},
    "Verteiler Garage":  {"key": "garage",  "ip": "192.168.0.230", "label": "Wago Garage"},
}
# Lese-Intervalle
RATE_DI_MS = 100      # Taster: kurze Druecke muessen sichtbar sein
RATE_DO_MS = 500
RATE_AI_S = 10
# WAGO 750-352: Ausgangs-Rueckleseadresse fuer FC1 = 0x0200 + Coil. VOR ORT PRUEFEN (README).
DO_READBACK_OFFSET = 0x200
# PT1000-Klemmen liefern 0,1 degC je Digit (signed 16 bit)
AI_SCALE = 0.1

# Bewegungsmelder (Paul bestaetigt 2026-12-27; K53.5/K53.6/K54.16 auch in logic.yaml aussenlicht_bewegung)
BEWEGUNG = {
    ("K8", 3): "GA Bewegung Decke", ("K8", 4): "WZ Bewegung Decke", ("K53", 3): "VR Bewegung Decke",
    ("K53", 4): "[A] Süd Bewegung", ("K53", 5): "[A] Esszimmer Bewegung",
    ("K53", 6): "[A] Eingang Bewegung", ("K54", 16): "[A] Tor Bewegung",
}
KONTAKT_WOERTER = {"Fen": "fenster", "Tür": "tuer", "Tü": "tuer", "Tor": "tor", "De": "decke"}


def slug(s):
    s = s.replace("ü", "ue").replace("Ü", "Ue").replace("ö", "oe").replace("Ö", "Oe") \
         .replace("ä", "ae").replace("Ä", "Ae").replace("ß", "ss")
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    s = re.sub(r"[^a-zA-Z0-9]+", "_", s).strip("_").lower()
    return re.sub(r"_+", "_", s)


WATCHDOG = r"""// Nur lesen (FC3): Zeit (x 100 ms), FC-Maske 1-16, Status (0 aus, 1 aktiv, 2 abgelaufen)
return [[['Zeit 0x1000', 0x1000], ['FC-Maske 0x1001', 0x1001], ['Status 0x1006', 0x1006]].map(([topic, address]) =>
    ({topic, payload: {value: 0, fc: 3, unitid: 1, address, quantity: 1}}))];
"""


def nid(*parts):
    return hashlib.sha1("|".join(map(str, parts)).encode()).hexdigest()[:16]


def read_csv(name):
    with open(SSOT / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def sensor_offsets():
    """Offsets aus logic.yaml (heizung: - name: 'SZ Heating logic' ... sensor_offset_C)."""
    off, cur = {}, None
    for line in (SSOT / "logic.yaml").read_text(encoding="utf-8").splitlines():
        m = re.match(r"\s*- name: (\S+) Heating logic", line)
        if m:
            cur = m.group(1)
        m = re.match(r"\s*sensor_offset_C:\s*(-?[\d.]+)", line)
        if m and cur:
            off[cur] = float(m.group(1))
    return off


def build_table():
    io = read_csv("io_mapping.csv")
    taster = read_csv("master_taster.csv")
    akt = read_csv("master_aktoren.csv")
    offs = sensor_offsets()

    t_by = {}
    for t in taster:
        for i, k in enumerate(t["DI_Kanaele"].split(",")):
            t_by[(t["Coupler"], t["Modul"], int(k))] = (t["Taster"], i + 1, t["Modbus_Adr_DI"].split(",")[i])
    a_by = {}
    for a in akt:
        if a["Modul"] and a["Kanal"]:
            a_by.setdefault((a["Coupler"], a["Modul"], int(a["Kanal"])), []).append(a)

    rows, count, warn = [], {}, []
    used = set()
    for r in io:
        v = r["Verteiler"]
        if v not in KOPPLER:
            continue
        typ = r["IO_Typ"]
        if typ in ("DI", "DI_230V"):
            art = "di"
        elif typ in ("DO_RELAY", "TRIAC_230V"):
            art = "do"
        elif typ == "AI_PT1000":
            art = "ai"
        else:
            continue  # DMX: nicht ueber Modbus
        c = count.setdefault((v, art), 0)
        count[(v, art)] = c + 1
        k = int(r["Kanal"])
        mod = r["Modul"]
        raum = r["Raum"].strip()
        key = (v, mod, k)
        kurz = f"{KOPPLER[v]['key']}_{mod.lower()}_{art}{k}"
        name, oid, rolle = None, None, "frei"

        if art == "di":
            if key in t_by:
                tn, idx, adr = t_by[key]
                if int(adr) != c:
                    warn.append(f"DI-Adresse {kurz}: master_taster {adr}, berechnet {c}")
                name = f"{tn} {idx}"
                rs = slug(tn.split()[0])
                oid = f"{rs}_taster_{slug(' '.join(tn.split()[1:]))}_{idx}"
                rolle = "taster"
            elif (mod, k) in BEWEGUNG:
                name = f"{BEWEGUNG[(mod, k)]} (K{mod[1:]}.{k})"
                oid = f"{slug(BEWEGUNG[(mod, k)])}_{slug(mod)}_{k}"
                rolle = "bewegung"
            elif r["Taster"] in KONTAKT_WOERTER or (r["Taster"] and raum in ("Aus", "Haus")):
                wort = KONTAKT_WOERTER.get(r["Taster"], slug(r["Taster"]) or "kontakt")
                name = f"{raum} {r['Taster']} Kontakt (K{mod[1:]}.{k})"
                oid = f"{slug(raum)}_kontakt_{wort}_{slug(mod)}_{k}"
                rolle = "kontakt"
            elif raum or r["Taster"]:
                name = f"{raum} {r['Taster']} (K{mod[1:]}.{k})".replace("  ", " ")
                oid = f"{slug(raum or 'io')}_eingang_{slug(mod)}_{k}"
                rolle = "eingang"
        elif art == "do":
            al = a_by.get(key, [])
            for a in al:
                if a["Modbus_Adr"] and int(a["Modbus_Adr"]) != c:
                    warn.append(f"DO-Adresse {kurz} ({a['Funktion']}): master_aktoren {a['Modbus_Adr']}, berechnet {c}")
            if al:
                fn = " / ".join(dict.fromkeys(a["Funktion"] for a in al))
                name = f"{fn} (K{mod[1:]}.{k})"
                oid = f"ausgang_{slug(fn)}_{slug(mod)}_{k}"
                rolle = al[0]["Funktionstyp"].lower()
            elif raum:
                name = f"{raum} {r['Relais'] or ''} (K{mod[1:]}.{k})".replace("  ", " ")
                oid = f"ausgang_{slug(raum)}_{slug(mod)}_{k}"
                rolle = "ausgang"
        else:  # ai
            al = a_by.get(key, [])
            if al:
                fn = al[0]["Funktion"]
                rk = fn.split()[0]
                name = f"{rk} Temperatur"
                oid = f"{slug(rk)}_temperatur"
                if al[0]["Modbus_Adr"] and int(al[0]["Modbus_Adr"]) != c:
                    warn.append(f"AI-Adresse {kurz}: master_aktoren {al[0]['Modbus_Adr']}, berechnet {c}")
                rolle = "temperatur"
            elif raum:
                name = f"{raum} Temperatur"
                oid = f"{slug(raum)}_temperatur"
                rolle = "temperatur"
        if not name:
            name = f"{KOPPLER[v]['label']} {mod} {art.upper()}{k} (frei)"
            oid = f"io_{kurz}"
        oid = oid.replace("__", "_")
        base = oid
        n = 2
        while oid in used:
            oid = f"{base}_{n}"; n += 1
        used.add(oid)
        offset = offs.get(name.split()[0], 0.0) if art == "ai" else 0.0
        rows.append({
            "koppler": KOPPLER[v]["key"], "ip": KOPPLER[v]["ip"], "modul": mod, "art": art,
            "kanal": k, "adresse": c, "rolle": rolle, "name": name, "object_id": oid,
            "topic": f"haus/io/{KOPPLER[v]['key']}/{mod.lower()}/{art}{k}",
            "offset_C": offset,
        })
    return rows, count, warn


def flow(rows, count):
    tab = nid("tab", "lesespiegel")
    broker = "mqtt_broker_mosquitto"
    nodes = [{
        "id": tab, "type": "tab", "label": "Lese-Spiegel (nur lesen)", "disabled": False,
        "info": "GENERIERT von tools/gen_lesespiegel.py - nicht von Hand aendern, sondern Generator anpassen.\n"
                "Liest beide Wagos NUR (FC1/FC2/FC4). Schreibt nichts auf den Modbus.\n"
                "Taster-Schwellen: Inject-Node 'Taster-Einstellungen'.",
    }, {
        "id": broker, "type": "mqtt-broker", "name": "mosquitto", "broker": "mosquitto", "port": "1883",
        "clientid": "nodered", "autoConnect": True, "usetls": False, "protocolVersion": "4", "keepalive": "60",
        "cleansession": True, "autoUnsubscribe": True,
        "birthTopic": "haus/nodered/status", "birthQos": "1", "birthRetain": "true", "birthPayload": "online", "birthMsg": {},
        "closeTopic": "haus/nodered/status", "closeQos": "1", "closeRetain": "true", "closePayload": "offline", "closeMsg": {},
        "willTopic": "haus/nodered/status", "willQos": "1", "willRetain": "true", "willPayload": "offline", "willMsg": {},
        "userProps": "", "sessionExpiry": "",
    }]
    y = 40
    mqtt_out = nid("mqttout")
    nodes.append({"id": mqtt_out, "type": "mqtt out", "z": tab, "name": "MQTT (topic/retain aus msg)", "topic": "",
                  "qos": "", "retain": "", "respTopic": "", "contentType": "", "userProps": "", "correl": "",
                  "expiry": "", "broker": broker, "x": 1150, "y": 300, "wires": []})

    # Taster-Einstellungen (global)
    nodes.append({"id": nid("cfg"), "type": "inject", "z": tab, "name": "Taster-Einstellungen",
                  "props": [{"p": "payload"}], "repeat": "", "crontab": "", "once": True, "onceDelay": "0.1",
                  "topic": "", "payload": json.dumps({"lang_ab_ms": 300, "halten_ab_ms": 500, "halten_intervall_ms": 250}),
                  "payloadType": "json", "x": 160, "y": y, "wires": [[nid("cfgfn")]]})
    nodes.append({"id": nid("cfgfn"), "type": "change", "z": tab, "name": "global.taster setzen",
                  "rules": [{"t": "set", "p": "taster", "pt": "global", "to": "payload", "tot": "msg"}],
                  "x": 400, "y": y, "wires": [[]]})
    y += 60

    for key in ("wohnung", "garage"):
        k_rows = [r for r in rows if r["koppler"] == key]
        info = next(v for v in KOPPLER.values() if v["key"] == key)
        client = nid("client", key)
        nodes.append({
            "id": client, "type": "modbus-client", "name": f"wago_{key}", "clienttype": "tcp",
            "bufferCommands": True, "stateLogEnabled": False, "queueLogEnabled": False, "failureLogEnabled": True,
            "tcpHost": info["ip"], "tcpPort": "502", "tcpType": "DEFAULT", "serialPort": "/dev/ttyUSB",
            "serialType": "RTU-BUFFERD", "serialBaudrate": "9600", "serialDatabits": "8", "serialStopbits": "1",
            "serialParity": "none", "serialConnectionDelay": "100", "serialAsciiResponseStartDelimiter": "0x3A",
            "unit_id": "1", "commandDelay": "1", "clientTimeout": "1000", "reconnectOnTimeout": True,
            "reconnectTimeout": "2000", "parallelUnitIdsAllowed": True, "showErrors": False, "showWarnings": True,
            "showLogs": False,
        })
        nodes.append({"id": nid("comment", key), "type": "comment", "z": tab, "name": f"{info['label']} {info['ip']}",
                      "info": "", "x": 150, "y": y, "wires": []})
        y += 40
        for art, dtype, adr, rate, unit in (
            ("di", "Input", 0, str(RATE_DI_MS), "ms"),
            ("do", "Coil", DO_READBACK_OFFSET, str(RATE_DO_MS), "ms"),
            ("ai", "InputRegister", 0, str(RATE_AI_S), "s"),
        ):
            n = count.get((next(v for v, i in KOPPLER.items() if i["key"] == key), art), 0)
            if not n:
                continue
            tab_rows = [{"i": r["adresse"], "t": r["topic"], "o": r["offset_C"], "x": 1 if r["rolle"] == "taster" else 0}
                        for r in k_rows if r["art"] == art]
            rd, fn = nid("read", key, art), nid("fn", key, art)
            nodes.append({
                "id": rd, "type": "modbus-read", "z": tab, "name": f"{key} {art.upper()} lesen",
                "topic": f"{key}/{art}", "showStatusActivities": False, "logIOActivities": False,
                "showErrors": True, "showWarnings": True, "unitid": "", "dataType": dtype, "adr": str(adr),
                "quantity": str(n), "rate": rate, "rateUnit": unit, "delayOnStart": True, "startDelayTime": "3",
                "server": client, "useIOFile": False, "ioFile": "", "useIOForPayload": False,
                "emptyMsgOnFail": False, "x": 180, "y": y, "wires": [[fn], []],
            })
            nodes.append({
                "id": fn, "type": "function", "z": tab, "name": f"{key} {art.upper()} -> MQTT",
                "func": FUNC[art].replace("__TABELLE__", json.dumps(tab_rows, ensure_ascii=False))
                                  .replace("__SCALE__", str(AI_SCALE)),
                "outputs": 1, "timeout": 0, "noerr": 0, "initialize": "", "finalize": FINALIZE if art == "di" else "",
                "libs": [], "x": 450, "y": y, "wires": [[mqtt_out]],
            })
            y += 60
        # Einmal-Abfrage des Koppler-Watchdogs (FC3, nur lesen). WAGO erlaubt hier nur 1 Register je Zugriff,
        # ein Block 0x1000..0x1002 wird mit "Illegal data address" abgelehnt.
        wi, wf, wg, wd = nid("wdinj", key), nid("wdfn", key), nid("wdget", key), nid("wddbg", key)
        nodes.append({"id": wi, "type": "inject", "z": tab, "name": f"{key}: Watchdog-Konfig lesen",
                      "props": [{"p": "payload"}], "payload": "", "payloadType": "date",
                      "repeat": "", "once": False, "topic": "", "x": 190, "y": y, "wires": [[wf]]})
        nodes.append({"id": wf, "type": "function", "z": tab, "name": "Register einzeln", "func": WATCHDOG,
                      "outputs": 1, "timeout": 0, "noerr": 0, "initialize": "", "finalize": "", "libs": [],
                      "x": 420, "y": y, "wires": [[wg]]})
        nodes.append({"id": wg, "type": "modbus-flex-getter", "z": tab, "name": "Watchdog lesen",
                      "showStatusActivities": False, "showErrors": True, "showWarnings": True, "logIOActivities": False,
                      "server": client, "useIOFile": False, "ioFile": "", "useIOForPayload": False,
                      "emptyMsgOnFail": False, "keepMsgProperties": True, "delayOnStart": False, "startDelayTime": "",
                      "x": 610, "y": y, "wires": [[wd], []]})
        nodes.append({"id": wd, "type": "debug", "z": tab, "name": f"{key} Watchdog", "active": True,
                      "tosidebar": True, "console": False, "tostatus": False,
                      "complete": "topic & ' = ' & payload[0]", "targetType": "jsonata", "statusVal": "", "statusType": "auto",
                      "x": 800, "y": y, "wires": []})
        y += 80

    # HA-Discovery
    disc_rows = [{k: r[k] for k in ("koppler", "modul", "art", "kanal", "rolle", "name", "object_id", "topic")} for r in rows]
    inj, dfn, sub = nid("disc_inj"), nid("disc_fn"), nid("disc_sub")
    nodes.append({"id": inj, "type": "inject", "z": tab, "name": "Discovery beim Start", "props": [],
                  "repeat": "", "crontab": "", "once": True, "onceDelay": "5", "topic": "",
                  "x": 160, "y": y, "wires": [[dfn]]})
    nodes.append({"id": sub, "type": "mqtt in", "z": tab, "name": "HA neu gestartet", "topic": "homeassistant/status",
                  "qos": "1", "datatype": "utf8", "broker": broker, "nl": False, "rap": True, "rh": 0, "inputs": 0,
                  "x": 160, "y": y + 40, "wires": [[dfn]]})
    nodes.append({"id": dfn, "type": "function", "z": tab, "name": "HA-Discovery",
                  "func": FUNC["disc"].replace("__TABELLE__", json.dumps(disc_rows, ensure_ascii=False)),
                  "outputs": 1, "timeout": 0, "noerr": 0, "initialize": "", "finalize": "", "libs": [],
                  "x": 450, "y": y + 20, "wires": [[mqtt_out]]})
    return nodes


FUNC = {
"di": r"""// GENERIERT. Digitale Eingaenge -> Zustand (retain) + Taster-Ereignisse.
// Tabelle: Index im Modbus-Array -> MQTT-Topic
const T = __TABELLE__;
const cfg = global.get('taster') || {lang_ab_ms: 300, halten_ab_ms: 500, halten_intervall_ms: 250};
const bits = msg.payload;
if (!Array.isArray(bits)) return null;
const last = context.get('last') || {};
const timers = context.get('timers') || {};
const out = [];
for (const r of T) {
    const v = !!bits[r.i];
    if (last[r.t] === v) continue;
    const erst = last[r.t] === undefined;
    last[r.t] = v;
    out.push({topic: r.t, payload: v ? 'ON' : 'OFF', retain: true});
    if (erst || !r.x) continue;      // erster Lesezyklus oder kein Taster: nur Zustand
    const ev = r.t + '/event';
    if (v) {
        const t0 = Date.now();
        const st = {t0, lang: false};
        st.hLang = setTimeout(() => {
            st.lang = true;
            node.send({topic: ev, payload: JSON.stringify({event_type: 'lang'}), retain: false});
        }, cfg.lang_ab_ms);
        st.hHalten = setTimeout(function tick() {
            node.send({topic: r.t + '/halten', payload: String(Date.now() - t0), retain: false});
            st.hHalten = setTimeout(tick, cfg.halten_intervall_ms);
        }, cfg.halten_ab_ms);
        timers[r.t] = st;
    } else {
        const st = timers[r.t];
        if (st) {
            clearTimeout(st.hLang); clearTimeout(st.hHalten);
            out.push({topic: ev, payload: JSON.stringify({event_type: st.lang ? 'lang_ende' : 'kurz'}), retain: false});
            delete timers[r.t];
        }
    }
}
context.set('last', last);
context.set('timers', timers);
return [out];
""",
"do": r"""// GENERIERT. Ausgangs-Rueckmeldung (nur gelesen) -> Zustand (retain).
const T = __TABELLE__;
const bits = msg.payload;
if (!Array.isArray(bits)) return null;
const last = context.get('last') || {};
const out = [];
for (const r of T) {
    const v = !!bits[r.i];
    if (last[r.t] === v) continue;
    last[r.t] = v;
    out.push({topic: r.t, payload: v ? 'ON' : 'OFF', retain: true});
}
context.set('last', last);
return [out];
""",
"ai": r"""// GENERIERT. PT1000 -> degC (0,1 degC/Digit, signed), Offset aus logic.yaml.
// Roh-Wert zusaetzlich unter <topic>/roh zur Kontrolle.
const T = __TABELLE__;
const regs = msg.payload;
if (!Array.isArray(regs)) return null;
const out = [];
for (const r of T) {
    let raw = regs[r.i];
    if (raw === undefined) continue;
    if (raw > 32767) raw -= 65536;
    const c = Math.round((raw * __SCALE__ + r.o) * 10) / 10;
    out.push({topic: r.t, payload: String(c), retain: true});
    out.push({topic: r.t + '/roh', payload: String(raw), retain: true});
}
return [out];
""",
"disc": r"""// GENERIERT. Home-Assistant-MQTT-Discovery fuer den Lese-Spiegel.
const T = __TABELLE__;
const avail = [{topic: 'haus/nodered/status'}];
const dev = k => ({identifiers: ['peter_wago_' + k], name: 'Wago ' + (k === 'wohnung' ? 'Wohnung' : 'Garage'),
                   manufacturer: 'WAGO', model: '750-352'});
const out = [];
for (const r of T) {
    const uid = 'peter_' + r.koppler + '_' + r.modul.toLowerCase() + '_' + r.art + r.kanal;
    const base = {name: r.name, unique_id: uid, object_id: r.object_id, state_topic: r.topic,
                  availability: avail, device: dev(r.koppler)};
    if (r.art === 'ai') {
        out.push({topic: 'homeassistant/sensor/' + uid + '/config', retain: true, payload: JSON.stringify(
            Object.assign(base, {device_class: 'temperature', unit_of_measurement: '°C', state_class: 'measurement'}))});
    } else {
        out.push({topic: 'homeassistant/binary_sensor/' + uid + '/config', retain: true, payload: JSON.stringify(
            // Fensterkontakt: Eingang ON = geschlossen (K54.8 getestet 2026-12-27). HA-Klasse window: on = offen.
            Object.assign(base, / Fen Kontakt /.test(r.name)
                ? {device_class: 'window', payload_on: 'OFF', payload_off: 'ON'}
                : r.rolle === 'bewegung' ? {device_class: 'motion', payload_on: 'ON', payload_off: 'OFF'}
                : {payload_on: 'ON', payload_off: 'OFF'}))});
        if (r.rolle === 'taster') {
            out.push({topic: 'homeassistant/event/' + uid + '/config', retain: true, payload: JSON.stringify({
                name: r.name + ' Ereignis', unique_id: uid + '_event', object_id: r.object_id + '_ereignis',
                state_topic: r.topic + '/event', event_types: ['kurz', 'lang', 'lang_ende'],
                availability: avail, device: dev(r.koppler)})});
        }
    }
}
node.status({fill: 'green', shape: 'dot', text: out.length + ' Discovery-Nachrichten'});
return [out];
""",
}
FINALIZE = r"""const timers = context.get('timers') || {};
for (const k in timers) { clearTimeout(timers[k].hLang); clearTimeout(timers[k].hHalten); }
context.set('timers', {});
"""


def main():
    rows, count, warn = build_table()
    OUT_FLOW.parent.mkdir(parents=True, exist_ok=True)
    nodes = flow(rows, count)
    OUT_FLOW.write_text(json.dumps(nodes, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    # Update ohne Config-Nodes: Broker-Passwort und Modbus-Clients in Node-RED bleiben erhalten.
    upd = [n for n in nodes if n["type"] not in ("mqtt-broker", "modbus-client")]
    OUT_UPDATE.write_text(json.dumps(upd, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    with open(OUT_TAB, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)
    for (v, art), n in sorted(count.items()):
        print(f"{KOPPLER[v]['key']:8s} {art}: {n}")
    for x in warn:
        print("WARNUNG:", x, file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
