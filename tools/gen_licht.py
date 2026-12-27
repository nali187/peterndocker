#!/usr/bin/env python3
"""Erzeugt den Licht-Flow im TROCKENLAUF aus der SSOT. Er schreibt nichts an Wago oder DMX.

Quelle:  smarthomemigration/logic.yaml (Taster, Szenen), master_taster.csv, master_aktoren.csv,
         parameters_referenz.md (Einschalt-Helligkeit), tools/licht_logik.js (Ablauf)
Ziel:    nodered/flows/licht_trocken.json (nutzt den vorhandenen Broker-Config-Node des Lese-Spiegels)

Aufruf:  python3 tools/gen_licht.py   (braucht PyYAML)
"""
import json, re, sys
from collections import defaultdict

import yaml

from gen_lesespiegel import KOPPLER, ROOT, SSOT, nid, read_csv, slug

OUT = ROOT / "nodered/flows/licht_trocken.json"
BROKER = "mqtt_broker_mosquitto"
# Per Bewegung/Lux geschaltet und noch nicht abgebildet: Abweichungen dort sind zu erwarten, zaehlen nicht.
AUTOMATIK = {"[A] Tor Dimlight", "[A] Eingang Dimlight", "[A] Esszimmer Dimlight", "[A] Terrasse L.R. Dimlight"}

# Am Trockenlauf beobachtet (2026-12-27): NEXTos laesst diese Lichter beim Einschalten der Gruppe aus.
PRESET_OHNE = {"KÜ Dimlight group": ["KÜ Spot Decke"]}


def io_topic(coupler, modul, art, kanal):
    return f"haus/io/{KOPPLER[coupler]['key']}/{modul.lower()}/{art}{kanal}"


def lichter_und_gruppen():
    preset = {m[1]: int(m[2]) for m in re.finditer(
        r"^\| (.+?) \| (\d+) \|$", (SSOT / "parameters_referenz.md").read_text(encoding="utf-8").split("\n## ")[1], re.M)}
    lichter, gruppen, relais = {}, defaultdict(list), defaultdict(list)
    for a in read_csv("master_aktoren.csv"):
        if a["Funktionstyp"] != "Licht":
            continue
        n = a["Funktion"]
        l = lichter.setdefault(n, {"slug": slug(n), "preset": preset[n]})
        if a["Ausgabe"] == "DMX":
            l["dmx"] = int(a["Kanal"])
        else:
            l["relais"] = io_topic(a["Coupler"], a["Modul"], "do", a["Kanal"])
            relais[l["relais"]].append(n)
        for g in a["Gesteuert_von"].split(" | "):
            if g.startswith("Gruppe:") and n not in gruppen[g[7:].strip()]:
                gruppen[g[7:].strip()].append(n)
    return lichter, dict(gruppen), dict(relais)


def aktionen(name, event, roh, lichter, gruppen, szenen):
    """Uebersetzt die Export-Aktionen. Der Export nennt nur das Ziel, nicht Start/Stopp:
    ANNAHME Taste 1 = ein/weiter, Taste 2 = aus/zurueck."""
    aus = event.endswith("_2")
    out = []
    for a in roh if isinstance(roh, list) else [roh]:
        art, ziel = a["aktion"], str(a.get("ziel", "")).strip()
        if art.startswith("licht_"):
            if ziel not in lichter and ziel not in gruppen:
                sys.exit(f"Unbekanntes Lichtziel {ziel!r} bei {name}")
            out.append({"licht_ein": ["ein", ziel], "licht_aus": ["aus", ziel], "licht_szene_ein": ["preset", ziel],
                        "licht_heller": ["dimmen", ziel, 1], "licht_dunkler": ["dimmen", ziel, -1],
                        "licht_dim_stop": ["dimm_stopp", ziel]}[art])
        elif art == "szene":
            if ziel not in szenen:
                sys.exit(f"Unbekannte Szene {ziel!r} bei {name}")
            out.append(["szene_aus" if aus else "szene", ziel])
        elif art == "sequenz":
            eff = a["effekt"]
            m = re.fullmatch(r"(.+) aus nach (\d+)s", eff[-1])
            if m:
                out.append(["aus", m[1]] if aus else ["zeit", m[1], int(m[2])])
            elif aus:
                out.append(["folge_reset", ziel])
            elif eff[0].startswith("Szene "):
                out.append(["folge", ziel, [e[6:] for e in eff]])
            else:
                out.append(["stufe", ziel, eff[0].removesuffix(" dimm-schritt")])
    return [a for i, a in enumerate(out) if a not in out[:i]]


def taster_tabelle(logic, lichter, gruppen, szenen):
    zeilen = defaultdict(list)
    for r in read_csv("master_taster.csv"):
        zeilen[r["Taster"]].append(r)
    tab = {}
    for t in logic["taster"]:
        r = zeilen[t["name"]].pop(0)      # "TE 1 links" gibt es zweimal, Reihenfolge wie im Export
        erwartet = {e.split(":")[0].replace("PRESSED", "druck_").strip() for e in r["Events"].split(" | ") if ":" in e}
        if t.get("events") and erwartet != set(t["events"]):
            sys.exit(f"{t['name']}: Events passen nicht zu master_taster: {erwartet} / {set(t['events'])}")
        k1, k2 = r["DI_Kanaele"].split(",")
        for ev, roh in (t.get("events") or {}).items():
            akt = aktionen(t["name"], ev, roh, lichter, gruppen, szenen)
            if not akt:
                continue
            ziele = {"1": [k1], "2": [k2], "stop": [k1, k2]}[ev.split("_")[1]]
            typ = {"kurz": "kurz", "druck": "druck", "lang": "lang"}[ev.split("_")[0]]
            for k in ziele:
                e = tab.setdefault(io_topic(r["Coupler"], r["Modul"], "di", k),
                                   {"name": f"{t['name']} {1 if k == k1 else 2}", "ev": {}})
                e["ev"]["lang_ende" if ev == "lang_stop" else typ] = akt
    return tab


def melder_tabelle(logic, lichter):
    tab = {}
    for m in logic["umwelt_automatik"]["innenlicht_automatik"]:
        if m["licht"] not in lichter or m["art"] not in ("bewegung", "kontakt"):
            sys.exit(f"innenlicht_automatik: ungueltiger Eintrag {m}")
        modul, kanal = m["eingang"].split(".")
        tab[io_topic("Verteiler " + m["verteiler"], modul, "di", kanal)] = {
            "licht": m["licht"], "art": m["art"], "nachlauf_s": m["nachlauf_s"]}
    return tab


def flow(daten):
    tab = nid("tab", "licht_trocken")
    fn, out, inj, disc = nid("licht", "fn"), nid("licht", "out"), nid("licht", "inj"), nid("licht", "disc")
    js = (ROOT / "tools/licht_logik.js").read_text(encoding="utf-8")
    nodes = [{"id": tab, "type": "tab", "label": "Licht (TROCKENLAUF)", "disabled": False,
              "info": "GENERIERT von tools/gen_licht.py - nicht von Hand aendern.\n"
                      "Berechnet nur, was die Lichtlogik schalten wuerde. Schreibt nichts an Wago oder DMX."}]
    for i, (n, topic) in enumerate((("Zustaende", "haus/io/+/+/+"), ("Taster-Ereignisse", "haus/io/+/+/+/event"))):
        nodes.append({"id": nid("licht", "in", i), "type": "mqtt in", "z": tab, "name": n, "topic": topic, "qos": "0",
                      "datatype": "utf8", "broker": BROKER, "nl": False, "rap": True, "rh": 0, "inputs": 0,
                      "x": 160, "y": 80 + 60 * i, "wires": [[fn]]})
    nodes += [
        {"id": fn, "type": "function", "z": tab, "name": "Licht-Logik (trocken)",
         "func": js.replace("__DATEN__", json.dumps(daten, ensure_ascii=False)), "outputs": 1, "timeout": 0, "noerr": 0,
         "initialize": "", "libs": [], "x": 440, "y": 110, "wires": [[out]],
         "finalize": "const s = context.get('s');\nif (s) {\n"
                     "    for (const g of [s.zeit, s.pruef]) for (const k in g) clearTimeout(g[k]);\n"
                     "    for (const k in s.dimm) clearInterval(s.dimm[k]);\n    context.set('s', undefined);\n}\n"},
        {"id": out, "type": "mqtt out", "z": tab, "name": "MQTT haus/trocken/licht", "topic": "", "qos": "", "retain": "",
         "respTopic": "", "contentType": "", "userProps": "", "correl": "", "expiry": "", "broker": BROKER,
         "x": 740, "y": 140, "wires": []},
        {"id": inj, "type": "inject", "z": tab, "name": "Discovery beim Start", "props": [], "repeat": "", "once": True,
         "onceDelay": "5", "topic": "", "x": 180, "y": 220, "wires": [[disc]]},
        {"id": nid("licht", "ha"), "type": "mqtt in", "z": tab, "name": "HA neu gestartet", "topic": "homeassistant/status",
         "qos": "0", "datatype": "utf8", "broker": BROKER, "nl": False, "rap": True, "rh": 0, "inputs": 0,
         "x": 170, "y": 280, "wires": [[disc]]},
        {"id": disc, "type": "function", "z": tab, "name": "HA-Discovery Trockenlauf", "func": DISCOVERY, "outputs": 1,
         "timeout": 0, "noerr": 0, "initialize": "", "finalize": "", "libs": [], "x": 450, "y": 250, "wires": [[out]]},
    ]
    return nodes


DISCOVERY = r"""const B = 'haus/trocken/licht/';
const S = [
    ['gleich', 'Licht-Trockenlauf Übereinstimmungen', 'zaehler', '{{ value_json.gleich }}'],
    ['abweichungen', 'Licht-Trockenlauf Abweichungen', 'zaehler', '{{ value_json.abweichung }}'],
    ['letzte_abweichung', 'Letzte Abweichung', 'abweichung',
     '{{ value_json.licht }}: soll {{ value_json.soll }}, ist {{ value_json.ist }}'],
    ['entscheidung', 'Letzte Entscheidung', 'entscheidung', '{{ (value_json.ausloeser ~ ": " ~ value_json.aktion)[:250] }}'],
];
return [S.map(([id, name, t, tpl]) => ({topic: 'homeassistant/sensor/peter_licht_trocken_' + id + '/config', retain: true,
    payload: JSON.stringify({name, unique_id: 'peter_licht_trocken_' + id, state_topic: B + t, value_template: tpl,
        json_attributes_topic: B + t, availability: [{topic: 'haus/nodered/status'}],
        device: {identifiers: ['peter_licht_trocken'], name: 'Licht-Trockenlauf'}})}))];
"""


def main():
    logic = yaml.safe_load((SSOT / "logic.yaml").read_text(encoding="utf-8"))
    lichter, gruppen, relais = lichter_und_gruppen()
    szenen = {s["name"]: [[w["licht"], w["wert"]] for w in s["werte"]] for s in logic["szenen"] if s.get("werte")}
    for n, w in szenen.items():
        for l, _ in w:
            if l not in lichter:
                sys.exit(f"Szene {n}: unbekanntes Licht {l!r}")
    daten = {"lichter": lichter, "gruppen": gruppen, "szenen": szenen, "relais": relais,
             "preset_ohne": PRESET_OHNE,
             "relais_slug": {r: slug(" ".join(n)) for r, n in relais.items()},
             "automatik": [r for r, n in relais.items() if AUTOMATIK & set(n)],
             "melder": melder_tabelle(logic, lichter),
             "taster": taster_tabelle(logic, lichter, gruppen, szenen)}
    OUT.write_text(json.dumps(flow(daten), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{len(lichter)} Lichter, {len(gruppen)} Gruppen, {len(szenen)} Szenen, {len(relais)} Relais, "
          f"{len(daten['taster'])} Tasterkanaele")
    return 0


if __name__ == "__main__":
    sys.exit(main())
