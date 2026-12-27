#!/usr/bin/env python3
"""Erzeugt den Musik-Flow (Tutondo-Zentrale per UDP <-> MQTT <-> Home Assistant) aus der SSOT.

Quelle:  smarthomemigration/logic.yaml (tutondo, Taster mit "aktion: audio"), master_taster.csv, tools/musik_logik.js
Ziel:    nodered/flows/musik.json (nutzt den vorhandenen Broker-Config-Node des Lese-Spiegels)

Aufruf:  python3 tools/gen_musik.py   (braucht PyYAML)
"""
import json
import re
import sys
from collections import defaultdict

import yaml

from gen_lesespiegel import KOPPLER, ROOT, SSOT, nid, read_csv, slug

OUT = ROOT / "nodered/flows/musik.json"
BROKER = "mqtt_broker_mosquitto"
BEFEHL = {"off": "aus", "Source +": "quelle_weiter", "Volume +": "lauter", "Volume -": "leiser"}


def taster_tabelle(logic):
    zeilen = defaultdict(list)
    for r in read_csv("master_taster.csv"):
        zeilen[r["Taster"]].append(r)
    tab, anzahl = {}, 0
    for t in logic["taster"]:
        r = zeilen[t["name"]].pop(0)      # "TE 1 links" gibt es zweimal, Reihenfolge wie im Export
        kanaele = r["DI_Kanaele"].split(",")
        for ev, roh in (t.get("events") or {}).items():
            akt = []
            for a in roh if isinstance(roh, list) else [roh]:
                if a["aktion"] != "audio":
                    continue
                m = re.fullmatch(r"Zone (\d) (.+)", a["ziel"].strip().replace("Voume", "Volume"))  # Tippfehler in NEXT
                if not m or m[2] not in BEFEHL or int(m[1]) not in logic["tutondo"]["zonen"]:
                    sys.exit(f"{t['name']}: unbekanntes Audioziel {a['ziel']!r}")
                akt.append([int(m[1]), BEFEHL[m[2]]])
            if not akt:
                continue
            art, taste = ev.split("_")
            topic = f"haus/io/{KOPPLER[r['Coupler']]['key']}/{r['Modul'].lower()}/di{kanaele[int(taste) - 1]}"
            tab.setdefault(topic, {"name": f"{t['name']} {taste}", "ev": {}})["ev"][art] = akt
            anzahl += len(akt)
    return tab, anzahl


DISCOVERY = r"""// GENERIERT von tools/gen_musik.py. Home-Assistant-MQTT-Discovery, ein Gerät je Zone.
const Z = __ZONEN__;
const QUELLEN = __QUELLEN__;      // Index = Quellennummer der Zentrale
const out = [];
for (const [nr, raum, slug] of Z) {
    const T = 'haus/musik/zone' + nr;
    const cmd = (befehl, wert) => JSON.stringify(Object.assign({zone: nr, befehl}, wert === undefined ? {} : {wert}));
    const neu = (art, id, p) => out.push({topic: 'homeassistant/' + art + '/peter_musik_' + nr + '_' + id + '/config', retain: true,
        payload: JSON.stringify(Object.assign({unique_id: 'peter_musik_' + nr + '_' + id,
            default_entity_id: art + '.musik_' + slug + '_' + id, command_topic: 'haus/aktion/musik',
            availability: [{topic: 'haus/nodered/status'}, {topic: 'haus/musik/status'}], availability_mode: 'all',
            device: {identifiers: ['peter_musik_' + nr], name: 'Musik ' + raum, manufacturer: 'Tutondo'}}, p))});
    const schalter = (id, name, icon, an, aus, feld) => neu('switch', id, {name, icon, state_topic: T,
        value_template: "{{ 'ON' if value_json." + feld + " else 'OFF' }}", state_on: 'ON', state_off: 'OFF',
        payload_on: cmd(an), payload_off: cmd(aus)});
    schalter('ein', 'Ein', 'mdi:music', 'ein', 'aus', 'ein');
    schalter('stumm', 'Stumm', 'mdi:volume-off', 'stumm', 'laut', 'stumm');
    neu('number', 'lautstaerke', {name: 'Lautstärke', icon: 'mdi:volume-high', state_topic: T, min: 0, max: 80, step: 1, mode: 'slider',
        value_template: '{{ value_json.lautstaerke }}',
        command_template: '{"zone":' + nr + ',"befehl":"lautstaerke","wert":{{ value | int }}}'});
    neu('select', 'quelle', {name: 'Quelle', icon: 'mdi:playlist-music', state_topic: T, options: QUELLEN,
        value_template: '{{ ' + JSON.stringify(QUELLEN) + '[value_json.quelle] }}',
        command_template: '{"zone":' + nr + ',"befehl":"quelle","wert":{{ ' + JSON.stringify(QUELLEN) + '.index(value) }}}'});
    for (const [id, name, icon] of [['lauter', 'Lauter', 'mdi:volume-plus'], ['leiser', 'Leiser', 'mdi:volume-minus'],
        ['quelle_weiter', 'Nächste Quelle', 'mdi:skip-next']]) neu('button', id, {name, icon, payload_press: cmd(id)});
}
out.push({topic: 'homeassistant/sensor/peter_musik_entscheidung/config', retain: true, payload: JSON.stringify({
    name: 'Letzter Musik-Taster', unique_id: 'peter_musik_entscheidung', default_entity_id: 'sensor.musik_letzter_taster',
    state_topic: 'haus/trocken/musik/entscheidung', json_attributes_topic: 'haus/trocken/musik/entscheidung',
    value_template: '{{ (value_json.ausloeser ~ ": " ~ value_json.aktion)[:250] }}',
    availability: [{topic: 'haus/nodered/status'}],
    device: {identifiers: ['peter_musik_zentrale'], name: 'Musik Zentrale', manufacturer: 'Tutondo'}})});
return [out];
"""

FINALIZE = """const s = context.get('s');
if (s) {
    clearTimeout(s.sendet);
    for (const k in s.nach) clearTimeout(s.nach[k]);
    for (const k in s.rampe) clearInterval(s.rampe[k]);
    context.set('s', undefined);
}
"""


def flow(tut, daten):
    ident = lambda k: nid("musik", k)
    tab, fn, uout, out, disc = nid("tab", "musik"), ident("fn"), ident("udpout"), ident("out"), ident("disc")
    zonen = [[z, r, slug(r)] for z, r in tut["zonen"].items()]
    quellen = tut.get("quellen") or [f"Quelle {i}" for i in range(8)]

    def mqtt_in(k, name, topic, y, ziel, rap):
        return {"id": ident(k), "type": "mqtt in", "z": tab, "name": name, "topic": topic, "qos": "0", "datatype": "utf8",
                "broker": BROKER, "nl": False, "rap": rap, "rh": 0, "inputs": 0, "x": 170, "y": y, "wires": [[ziel]]}

    def funktion(k, name, code, x, y, wires, ende=""):
        return {"id": ident(k), "type": "function", "z": tab, "name": name, "func": code, "outputs": len(wires), "timeout": 0,
                "noerr": 0, "initialize": "", "finalize": ende, "libs": [], "x": x, "y": y, "wires": wires}

    def inject(k, name, y, ziel, **kw):
        return {"id": ident(k), "type": "inject", "z": tab, "name": name, "props": [], "repeat": "", "crontab": "",
                "once": True, "onceDelay": "0.1", "topic": "", "x": 170, "y": y, "wires": [[ziel]], **kw}

    js = (ROOT / "tools/musik_logik.js").read_text(encoding="utf-8")
    return [
        {"id": tab, "type": "tab", "label": "Musik (Tutondo)", "disabled": False,
         "info": "GENERIERT von tools/gen_musik.py - nicht von Hand aendern.\nWandtaster senden erst, wenn im Inject "
                 "'Musik-Einstellungen' taster_aktiv auf true steht (erst nach dem Umstieg, sonst doppelt mit NEXTos)."},
        inject("cfg", "Musik-Einstellungen", 40, ident("setcfg"), props=[{"p": "payload"}], payloadType="json",
               payload=json.dumps({"taster_aktiv": False, "rampe_ms": 400, "rampe_max_ms": 5000})),
        funktion("setcfg", "merken", "global.set('musik', msg.payload);\nnode.status({text: 'Taster ' + "
                 "(msg.payload.taster_aktiv ? 'AKTIV' : 'nur Trockenlauf')});\nreturn null;", 440, 40, [[]]),
        # Die Zentrale antwortet nur an Port 53280. Udp out nutzt denselben Port (outport) und damit denselben Socket.
        {"id": ident("udpin"), "type": "udp in", "z": tab, "name": "Antworten der Zentrale", "iface": "",
         "port": str(tut["udp_port"]), "ipv": "udp4", "multicast": "false", "group": "", "datatype": "buffer",
         "x": 170, "y": 100, "wires": [[fn]]},
        inject("takt", "alle 0,2 s eine Zone", 160, fn, props=[{"p": "topic", "vt": "str"}], topic="takt", repeat="0.2",
               onceDelay="2"),
        mqtt_in("aktion", "Befehle", "haus/aktion/musik", 220, fn, False),
        mqtt_in("di", "Taster gedrückt", "haus/io/+/+/+", 280, fn, True),
        mqtt_in("ev", "Taster-Ereignisse", "haus/io/+/+/+/event", 340, fn, False),
        funktion("fn", "Musik-Logik", js.replace("__DATEN__", json.dumps(daten, ensure_ascii=False)), 440, 190,
                 [[uout], [out]], FINALIZE),
        {"id": uout, "type": "udp out", "z": tab, "name": "Tutondo", "addr": tut["ip"], "iface": "", "port": str(tut["udp_port"]),
         "ipv": "udp4", "outport": str(tut["udp_port"]), "base64": False, "multicast": "false", "x": 700, "y": 160, "wires": []},
        {"id": out, "type": "mqtt out", "z": tab, "name": "MQTT haus/musik", "topic": "", "qos": "", "retain": "",
         "respTopic": "", "contentType": "", "userProps": "", "correl": "", "expiry": "", "broker": BROKER,
         "x": 720, "y": 260, "wires": []},
        mqtt_in("letzt", "Gemerkter Zustand", "haus/musik/letzt/+", 540, fn, False),
        inject("inj", "Discovery beim Start", 420, disc, onceDelay="5"),
        mqtt_in("ha", "HA neu gestartet", "homeassistant/status", 480, disc, True),
        funktion("disc", "HA-Discovery Musik", DISCOVERY.replace("__ZONEN__", json.dumps(zonen, ensure_ascii=False))
                 .replace("__QUELLEN__", json.dumps(quellen, ensure_ascii=False)), 450, 450, [[out]]),
    ]


def main():
    logic = yaml.safe_load((SSOT / "logic.yaml").read_text(encoding="utf-8"))
    tut = logic["tutondo"]
    tab, anzahl = taster_tabelle(logic)
    OUT.write_text(json.dumps(flow(tut, {"ip": tut["ip"], "zonen": list(tut["zonen"]), "taster": tab}),
                              ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{len(tut['zonen'])} Zonen, {len(tab)} Tasterkanaele, {anzahl} Aktionen")
    return 0


if __name__ == "__main__":
    sys.exit(main())
