#!/usr/bin/env python3
"""Erzeugt den Wetterstations-Flow (Elsner P03/3-RS485 basic -> MQTT -> Home Assistant).

Die Station sendet ungefragt 1x pro Sekunde 40 Byte (19200 8N1). Der Flow hört nur mit:
Er enthält keinen seriellen Ausgang, kann also nichts auf den Bus senden.

Aufruf:  python3 tools/gen_wetter.py   ->  nodered/flows/wetterstation.json
"""
import json
import sys

from gen_lesespiegel import ROOT, nid

OUT = ROOT / "nodered/flows/wetterstation.json"
BROKER = "mqtt_broker_mosquitto"

LOGIK = r"""// GENERIERT von tools/gen_wetter.py. Eingang: serielle Daten (Buffer) oder msg.topic 'takt' (alle 10 s).
// Telegramm: W, Temp(5), Sonne S/W/O je 2 (klx), Daemmerung J/N, Tageslicht 3 (lx), Wind 4 (m/s),
// Regen J/N, 14 ungenutzt, Pruefsumme 4 (Summe Byte 1-35), 0x03
const LAENGE = 40;
const s = context.get('s') || {rest: [], sek: [], gueltig: 0, verworfen: 0, zeit: 0, status: null, alt: null};
context.set('s', s);
const aus = [];
const jetzt = Date.now();

function melden() {
    if (!s.sek.length) return;
    const l = s.sek[s.sek.length - 1];
    const wind = s.sek.map(t => t.wind);
    aus.push({topic: 'haus/wetter/station', retain: true, payload: JSON.stringify({
        temperatur_c: l.temperatur, sonne_sued_lx: l.sued, sonne_west_lx: l.west, sonne_ost_lx: l.ost,
        tageslicht_lx: l.tageslicht, daemmerung: l.daemmerung, regen: l.regen,
        wind_ms: Math.round(wind.reduce((a, b) => a + b, 0) / wind.length * 10) / 10,
        wind_spitze_ms: Math.max(...wind),
        telegramme_10s: s.sek.length, telegramme: s.gueltig, verworfene_byte: s.verworfen})});
}
function status(neu) {
    if (s.status === neu) return;
    s.status = neu;
    aus.push({topic: 'haus/wetter/status', payload: neu, retain: true});
}

if (msg.topic === 'takt') {
    if (jetzt - s.zeit < 10000) melden(); else status('offline');
    s.sek = [];
    node.status(s.status === 'online' ? {fill: 'green', shape: 'dot', text: s.gueltig + ' Telegramme, ' + s.verworfen + ' Byte verworfen'}
        : {fill: 'red', shape: 'ring', text: 'keine Telegramme'});
    return [aus];
}
if (!Buffer.isBuffer(msg.payload)) return null;

let b = Buffer.concat([Buffer.from(s.rest), msg.payload]);
let i = 0;
while (b.length - i >= LAENGE) {
    const t = b.subarray(i, i + LAENGE);
    const text = t.toString('latin1');
    const summe = t.subarray(0, 35).reduce((a, c) => a + c, 0);
    const m = /^W([+-]\d\d\.\d)(\d\d)(\d\d)(\d\d)([JN])(\d{3})(\d\d\.\d)([JN])/.exec(text);
    if (!m || t[39] !== 3 || !/^\d{4}$/.test(text.slice(35, 39)) || Number(text.slice(35, 39)) !== summe) {
        i++;
        if (s.gueltig) s.verworfen++;      // Bruchstueck beim Start zaehlt nicht
        continue;
    }
    i += LAENGE;
    s.gueltig++;
    s.zeit = jetzt;
    const w = {temperatur: Number(m[1]), sued: m[2] * 1000, west: m[3] * 1000, ost: m[4] * 1000,
               daemmerung: m[5] === 'J', tageslicht: Number(m[6]), wind: Number(m[7]), regen: m[8] === 'J'};
    s.sek.push(w);
    // Sekundenwerte fuer spaetere Logik (Windalarm, Aussenlicht). Dort immer das Alter ueber "zeit" pruefen!
    global.set('wetter', Object.assign({zeit: jetzt}, w));
    status('online');
    const neu = w.regen + '|' + w.daemmerung;
    if (s.alt !== neu) { s.alt = neu; melden(); }      // Regen und Daemmerung sofort, Rest im 10-s-Takt
}
s.rest = [...b.subarray(i)];
return aus.length ? [aus] : null;
"""

DISCOVERY = r"""// GENERIERT von tools/gen_wetter.py. Home-Assistant-MQTT-Discovery.
const T = 'haus/wetter/station';
// default_entity_id statt object_id: object_id wird seit HA 2026.4 nicht mehr ausgewertet
const gemeinsam = (art, id, name) => ({name, unique_id: 'peter_wetter_' + id, default_entity_id: art + '.wetter_' + id, state_topic: T,
    availability: [{topic: 'haus/nodered/status'}, {topic: 'haus/wetter/status'}], availability_mode: 'all',
    device: {identifiers: ['peter_wetterstation'], name: 'Wetterstation', manufacturer: 'Elsner', model: 'P03/3-RS485 basic'}});
const mess = (id, name, feld, einheit, klasse) => ['sensor', id, Object.assign(gemeinsam('sensor', id, name),
    {value_template: '{{ value_json.' + feld + ' }}', state_class: 'measurement'},
    einheit ? {unit_of_measurement: einheit} : {}, klasse ? {device_class: klasse} : {})];
const janein = (id, name, feld, klasse) => ['binary_sensor', id, Object.assign(gemeinsam('binary_sensor', id, name),
    {value_template: "{{ 'ON' if value_json." + feld + " else 'OFF' }}"}, klasse ? {device_class: klasse} : {})];
const E = [
    mess('temperatur', 'Außentemperatur', 'temperatur_c', '°C', 'temperature'),
    mess('wind', 'Wind (Mittel 10 s)', 'wind_ms', 'm/s', 'wind_speed'),
    mess('wind_spitze', 'Wind (Spitze 10 s)', 'wind_spitze_ms', 'm/s', 'wind_speed'),
    mess('sonne_sued', 'Sonne Süd', 'sonne_sued_lx', 'lx', 'illuminance'),
    mess('sonne_west', 'Sonne West', 'sonne_west_lx', 'lx', 'illuminance'),
    mess('sonne_ost', 'Sonne Ost', 'sonne_ost_lx', 'lx', 'illuminance'),
    mess('tageslicht', 'Tageslicht (max. 999 lx)', 'tageslicht_lx', 'lx', 'illuminance'),
    janein('regen', 'Regen', 'regen', 'moisture'),
    janein('daemmerung', 'Dämmerung (unter 10 lx)', 'daemmerung'),
    mess('telegramme_10s', 'Telegramme je 10 s', 'telegramme_10s'),
    mess('verworfen', 'Verworfene Byte seit Deploy', 'verworfene_byte'),
];
for (const e of E.slice(-2)) e[2].entity_category = 'diagnostic';
return [E.map(([art, id, p]) => ({topic: 'homeassistant/' + art + '/peter_wetter_' + id + '/config', retain: true,
    payload: JSON.stringify(p)}))];
"""


def funktion(ident, tab, name, code, x, y, ziel):
    return {"id": ident, "type": "function", "z": tab, "name": name, "func": code, "outputs": 1, "timeout": 0,
            "noerr": 0, "initialize": "", "finalize": "", "libs": [], "x": x, "y": y, "wires": [[ziel]]}


def flow():
    tab, port = nid("tab", "wetter"), nid("wetter", "port")
    fn, out, disc = nid("wetter", "fn"), nid("wetter", "out"), nid("wetter", "disc")
    return [
        {"id": tab, "type": "tab", "label": "Wetterstation (nur mithören)", "disabled": False,
         "info": "GENERIERT von tools/gen_wetter.py - nicht von Hand aendern.\n"
                 "Elsner P03/3-RS485 basic. Kein serieller Ausgang, sendet nie auf den Bus."},
        {"id": port, "type": "serial-port", "name": "rs485_wetter", "serialport": "${RS485_WETTER}",
         "serialbaud": "19200", "databits": "8", "parity": "none", "stopbits": "1", "waitfor": "", "dtr": "none",
         "rts": "none", "cts": "none", "dsr": "none", "newline": "50", "bin": "bin", "out": "interbyte",
         "addchar": "", "responsetimeout": "10000"},
        {"id": nid("wetter", "in"), "type": "serial in", "z": tab, "name": "Wetterstation", "serial": port,
         "x": 150, "y": 80, "wires": [[fn]]},
        {"id": nid("wetter", "takt"), "type": "inject", "z": tab, "name": "alle 10 s",
         "props": [{"p": "topic", "vt": "str"}], "repeat": "10", "crontab": "", "once": False, "onceDelay": "",
         "topic": "takt", "x": 150, "y": 140, "wires": [[fn]]},
        funktion(fn, tab, "Telegramm prüfen", LOGIK, 400, 110, out),
        {"id": out, "type": "mqtt out", "z": tab, "name": "MQTT haus/wetter", "topic": "", "qos": "", "retain": "",
         "respTopic": "", "contentType": "", "userProps": "", "correl": "", "expiry": "", "broker": BROKER,
         "x": 680, "y": 140, "wires": []},
        {"id": nid("wetter", "inj"), "type": "inject", "z": tab, "name": "Discovery beim Start", "props": [],
         "repeat": "", "crontab": "", "once": True, "onceDelay": "5", "topic": "", "x": 180, "y": 220, "wires": [[disc]]},
        {"id": nid("wetter", "ha"), "type": "mqtt in", "z": tab, "name": "HA neu gestartet",
         "topic": "homeassistant/status", "qos": "0", "datatype": "utf8", "broker": BROKER, "nl": False, "rap": True,
         "rh": 0, "inputs": 0, "x": 170, "y": 280, "wires": [[disc]]},
        funktion(disc, tab, "HA-Discovery Wetterstation", DISCOVERY, 450, 250, out),
    ]


def main():
    OUT.write_text(json.dumps(flow(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{OUT.relative_to(ROOT)} geschrieben")
    return 0


if __name__ == "__main__":
    sys.exit(main())
