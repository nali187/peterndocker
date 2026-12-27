#!/usr/bin/env python3
"""Erzeugt den Zähler-Flow (3x Schneider iEM3155) durch passives Mithören der NEXTos-Abfragen.

NEXTos fragt die Zähler per Modbus RTU ab (19200 8E1): Leistung und Strom alle 10 s, Spannung und
Energie alle 60 s (gemessen 2026-12-27). Der Flow liest Anfrage und Antwort mit. Er enthält keinen
seriellen Ausgang, kann also nicht auf den Bus senden. Nach dem Umstieg muss Node-RED selbst abfragen.

Aufruf:  python3 tools/gen_zaehler.py   ->  nodered/flows/zaehler_mithoeren.json
"""
import json
import sys

from gen_lesespiegel import ROOT, nid
from gen_wetter import BROKER, funktion

OUT = ROOT / "nodered/flows/zaehler_mithoeren.json"

LOGIK = r"""// GENERIERT von tools/gen_zaehler.py. Eingang: serielle Daten (Buffer) oder msg.topic 'takt' (alle 10 s).
const ZAEHLER = {10: 'heizung', 20: 'hauptzaehler', 30: 'warmwasser'};
// Registernummer laut Schneider-Handbuch: [Feld, Format, Faktor, Nachkommastellen]
const R = {
    3000: ['strom_l1_a', 'f', 1, 3], 3002: ['strom_l2_a', 'f', 1, 3], 3004: ['strom_l3_a', 'f', 1, 3],
    3028: ['spannung_l1_v', 'f', 1, 1], 3030: ['spannung_l2_v', 'f', 1, 1], 3032: ['spannung_l3_v', 'f', 1, 1],
    3054: ['leistung_l1_w', 'f', 1000, 1], 3056: ['leistung_l2_w', 'f', 1000, 1], 3058: ['leistung_l3_w', 'f', 1000, 1],
    3060: ['leistung_w', 'f', 1000, 1],
    3204: ['energie_bezug_kwh', 'q', 0.001, 3], 3208: ['energie_lieferung_kwh', 'q', 0.001, 3],
};
const FRISCH = {leistung_w: 60000, energie_bezug_kwh: 300000};      // sonst gilt der Zaehler als offline
const s = context.get('s') || {rest: [], rx: 0, offen: null, z: {}, status: {}, ok: 0, unlesbar: 0};
context.set('s', s);
const aus = [];
const jetzt = Date.now();

function crcOk(b, n) {      // CRC16 Modbus ueber n Byte, danach low, high
    let c = 0xFFFF;
    for (let i = 0; i < n; i++) {
        c ^= b[i];
        for (let k = 0; k < 8; k++) c = c & 1 ? (c >> 1) ^ 0xA001 : c >> 1;
    }
    return b[n] === (c & 255) && b[n + 1] === c >> 8;
}
function frisch(a) {
    const zeit = (s.z[a] || {}).zeit || {};
    return Object.keys(FRISCH).every(f => zeit[f] && jetzt - zeit[f] < FRISCH[f]);
}
function status(a) {
    const neu = frisch(a) ? 'online' : 'offline';
    if (s.status[a] === neu) return;
    s.status[a] = neu;
    aus.push({topic: 'haus/zaehler/' + ZAEHLER[a] + '/status', payload: neu, retain: true});
}
function antwort(a, start, d) {
    const z = s.z[a] = s.z[a] || {werte: {}, zeit: {}};
    let leistung = false;
    for (const reg in R) {
        const [feld, fmt, faktor, stellen] = R[reg];
        const o = 2 * (reg - start);
        if (o < 0 || o + (fmt === 'q' ? 8 : 4) > d.length) continue;
        const v = fmt === 'q' ? Number(d.readBigInt64BE(o)) : d.readFloatBE(o);
        if (!Number.isFinite(v)) { delete z.werte[feld]; continue; }
        z.werte[feld] = Number((v * faktor).toFixed(stellen));
        z.zeit[feld] = jetzt;
        if (feld === 'leistung_w') leistung = true;
    }
    status(a);
    // Nicht retained: Telegraf soll nach einem Neustart keine alten Werte mit neuer Uhrzeit speichern.
    if (leistung && frisch(a)) aus.push({topic: 'haus/zaehler/' + ZAEHLER[a], payload: JSON.stringify(z.werte), retain: false});
}

if (msg.topic === 'takt') {
    for (const a in ZAEHLER) status(a);
    const n = Object.values(s.status).filter(x => x === 'online').length;
    node.status({fill: n === 3 ? 'green' : n ? 'yellow' : 'red', shape: n ? 'dot' : 'ring',
        text: n + ' von 3 online, ' + s.ok + ' Antworten, ' + s.unlesbar + ' Byte unlesbar'});
    return aus.length ? [aus] : null;
}
if (!Buffer.isBuffer(msg.payload)) return null;

if (jetzt - s.rx > 1000) s.rest = [];      // angefangenes Telegramm ist nach 1 s Pause wertlos
s.rx = jetzt;
const b = Buffer.concat([Buffer.from(s.rest), msg.payload]);
let i = 0;
while (b.length - i >= 5) {
    const t = b.subarray(i);
    if (t[1] === 3) {
        if (t.length >= 8 && crcOk(t, 6)) {                       // Anfrage von NEXTos
            s.offen = {a: t[0], start: t.readUInt16BE(2) + 1, n: t.readUInt16BE(4)};
            i += 8;
            continue;
        }
        const n = 5 + t[2];
        if (t[2] && t.length >= n && crcOk(t, n - 2)) {           // Antwort des Zaehlers
            const o = s.offen;
            if (o && o.a === t[0] && t[2] === 2 * o.n && ZAEHLER[o.a]) { s.ok++; antwort(o.a, o.start, t.subarray(3, n - 2)); }
            s.offen = null;
            i += n;
            continue;
        }
        if (t.length < Math.max(8, n)) break;                     // Rest kommt noch
    }
    i++;
    if (s.ok) s.unlesbar++;                                       // Bruchstueck beim Start zaehlt nicht
}
s.rest = [...b.subarray(i)];
return aus.length ? [aus] : null;
"""

DISCOVERY = r"""// GENERIERT von tools/gen_zaehler.py. Home-Assistant-MQTT-Discovery.
const Z = {heizung: ['Zähler Heizung', '10'], hauptzaehler: ['Hauptzähler', '20'], warmwasser: ['Zähler Warmwasser', '30']};
const F = [['leistung_w', 'Leistung', 'W', 'power', 'measurement'],
    ['energie_bezug_kwh', 'Energie Bezug', 'kWh', 'energy', 'total_increasing'],
    ['energie_lieferung_kwh', 'Energie Lieferung', 'kWh', 'energy', 'total_increasing']];
for (const l of ['1', '2', '3']) F.push(['leistung_l' + l + '_w', 'Leistung L' + l, 'W', 'power', 'measurement'],
    ['strom_l' + l + '_a', 'Strom L' + l, 'A', 'current', 'measurement'],
    ['spannung_l' + l + '_v', 'Spannung L' + l, 'V', 'voltage', 'measurement']);
const out = [];
for (const z in Z) for (const [feld, name, einheit, klasse, art] of F) {
    if (feld === 'energie_lieferung_kwh' && z !== 'hauptzaehler') continue;      // nur dort sinnvoll
    const id = 'zaehler_' + z + '_' + feld.replace(/_[a-z]+$/, '');
    out.push({topic: 'homeassistant/sensor/peter_' + id + '/config', retain: true, payload: JSON.stringify({
        name, unique_id: 'peter_' + id, default_entity_id: 'sensor.' + id, state_topic: 'haus/zaehler/' + z,
        value_template: '{{ value_json.' + feld + ' | default(none) }}', unit_of_measurement: einheit, device_class: klasse,
        state_class: art, availability: [{topic: 'haus/nodered/status'}, {topic: 'haus/zaehler/' + z + '/status'}],
        availability_mode: 'all', device: {identifiers: ['peter_zaehler_' + z], name: Z[z][0], manufacturer: 'Schneider Electric',
            model: 'iEM3155 (Adresse ' + Z[z][1] + ')'}})});
}
return [out];
"""


def flow():
    tab, port = nid("tab", "zaehler"), nid("zaehler", "port")
    fn, out, disc = nid("zaehler", "fn"), nid("zaehler", "out"), nid("zaehler", "disc")
    return [
        {"id": tab, "type": "tab", "label": "Zähler (nur mithören)", "disabled": False,
         "info": "GENERIERT von tools/gen_zaehler.py - nicht von Hand aendern.\n"
                 "Liest mit, was NEXTos von den iEM3155 abfragt. Kein serieller Ausgang, sendet nie auf den Bus.\n"
                 "Funktioniert nur, solange NEXTos die Zaehler abfragt."},
        {"id": port, "type": "serial-port", "name": "rs485_zaehler", "serialport": "${RS485_ZAEHLER}",
         "serialbaud": "19200", "databits": "8", "parity": "even", "stopbits": "1", "waitfor": "", "dtr": "none",
         "rts": "none", "cts": "none", "dsr": "none", "newline": "50", "bin": "bin", "out": "interbyte",
         "addchar": "", "responsetimeout": "10000"},
        {"id": nid("zaehler", "in"), "type": "serial in", "z": tab, "name": "Zählerbus", "serial": port,
         "x": 140, "y": 80, "wires": [[fn]]},
        {"id": nid("zaehler", "takt"), "type": "inject", "z": tab, "name": "alle 10 s",
         "props": [{"p": "topic", "vt": "str"}], "repeat": "10", "crontab": "", "once": False, "onceDelay": "",
         "topic": "takt", "x": 150, "y": 140, "wires": [[fn]]},
        funktion(fn, tab, "Zählerantworten lesen", LOGIK, 410, 110, out),
        {"id": out, "type": "mqtt out", "z": tab, "name": "MQTT haus/zaehler", "topic": "", "qos": "1", "retain": "",
         "respTopic": "", "contentType": "", "userProps": "", "correl": "", "expiry": "", "broker": BROKER,
         "x": 690, "y": 140, "wires": []},
        {"id": nid("zaehler", "inj"), "type": "inject", "z": tab, "name": "Discovery beim Start", "props": [],
         "repeat": "", "crontab": "", "once": True, "onceDelay": "5", "topic": "", "x": 180, "y": 220, "wires": [[disc]]},
        {"id": nid("zaehler", "ha"), "type": "mqtt in", "z": tab, "name": "HA neu gestartet",
         "topic": "homeassistant/status", "qos": "0", "datatype": "utf8", "broker": BROKER, "nl": False, "rap": True,
         "rh": 0, "inputs": 0, "x": 170, "y": 280, "wires": [[disc]]},
        funktion(disc, tab, "HA-Discovery Zähler", DISCOVERY, 430, 250, out),
    ]


def main():
    OUT.write_text(json.dumps(flow(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{OUT.relative_to(ROOT)} geschrieben")
    return 0


if __name__ == "__main__":
    sys.exit(main())
