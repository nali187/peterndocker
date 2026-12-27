# Node-RED-Flows

## lesespiegel.json – beide Wagos nur lesen (Phase 1)

Generiert aus der SSOT mit `python3 tools/gen_lesespiegel.py` (liest
`smarthomemigration/master_*.csv`, `io_mapping.csv`, Offsets aus `logic.yaml`).
Nie von Hand editieren, sondern Generator anpassen und neu erzeugen.
`nodered/io_tabelle.csv` ist die Übersicht Kanal → Topic → HA-Entity.

**Schreibt nichts auf die Wagos.** Nur FC1/FC2/FC3/FC4. Damit ist Parallelbetrieb
mit NEXTos erlaubt (CLAUDE.md: nie zwei schreibende Master).

| Was | Modbus | Takt | MQTT |
|---|---|---|---|
| Digitale Eingänge | FC2 ab 0 | 100 ms | `haus/io/<koppler>/<modul>/diN` ON/OFF (retain) |
| Taster-Ereignisse | – | – | `…/diN/event` `{"event_type":"kurz|lang|lang_ende"}`, `…/diN/halten` (ms) |
| Ausgänge (Rücklesen) | FC1 ab 512 (0x200) | 500 ms | `…/doN` ON/OFF (retain) |
| PT1000 | FC4 ab 0 | 10 s | `…/aiN` °C inkl. Offset, `…/aiN/roh` |
| Watchdog-Konfig | FC3 0x1000, 0x1001, 0x1006 einzeln | nur per Knopf | Debug-Seitenleiste |

Ereignisse gibt es nur für Taster. Kontakte (Fenster, Tür) liefern nur den Zustand.
Fensterkontakte (K53.7–K54.8 außer Tür K54.2): In MQTT gilt ON = geschlossen, OFF = offen (Rohwert). HA zeigt sie als
„Offen“/„Geschlossen“ (Discovery dreht die Werte). Getestet ist K54.8, die übrigen sind angenommen.
Tür-/Torkontakte bleiben An/Aus, bis ihre Polarität geprüft ist.
Garagentor und -tür (K54.9–12) sind noch nicht verkabelt (Stand 2026-12-27).
Bewegungsmelder: K8.3, K8.4, K53.3–6, K54.16 (ON = Bewegung).
Schwellen (lang ab 300 ms, halten ab 500 ms, alle 250 ms) stehen im Inject
„Taster-Einstellungen“ und sind dort änderbar.

### Import

1. Palette: nur `node-red` und `node-red-contrib-modbus` (≥ 5.62) installiert.
2. Alten Broker-Config-Node `mosquitto` löschen (wird von keinem Node benutzt).
3. Menü → Import → Datei `nodered/flows/lesespiegel.json` → Import.
4. Config-Node `mosquitto` (neu importiert) öffnen → Security → Benutzer `nodered` + Passwort.
5. Deploy.

### Prüfschritte (ungetestet, Hardware nötig)

1. Verbindung: Beide Modbus-Clients zeigen „active“ unter den Read-Nodes.
2. Daten kommen an:
   `docker exec -it mosquitto sh -c 'read -s P; mosquitto_sub -u nodered -P "$P" -t "haus/io/#" -v -C 20'`
   → 20 Zeilen mit ON/OFF bzw. Temperaturen.
3. Offset Rücklesen: Ein Licht über den Wandtaster einschalten; das zugehörige `…/doN`
   muss auf ON gehen (Name in `io_tabelle.csv`). Bleiben alle DO auf OFF oder springt
   ein falscher Kanal, stimmt 0x200 nicht.
4. Taster: Kurz drücken → `event kurz`, lang halten → `lang`, `halten`…, `lang_ende`.
5. Temperaturen mit dem NEXTos-Display vergleichen (Offsets SZ −1, BÜr −2, BÜg −2, WE +3).
6. HA: Einstellungen → Geräte → MQTT → „Wago Wohnung“/„Wago Garage“ mit Entities.
7. Watchdog: Knopf „Watchdog-Konfig lesen“ je Koppler, Wert aus der Debug-Seitenleiste
   an Claude melden (siehe offene Frage im PR).

### Update eines schon importierten Lese-Spiegels

`lesespiegel_update.json` enthält keine Config-Nodes, das Broker-Passwort bleibt erhalten.

1. Tab „Lese-Spiegel“ öffnen → Menü → Flows → Löschen. Die Konfigurations-Nodes **nicht** löschen.
   Noch nicht deployen.
2. Import → `lesespiegel_update.json`, dann Deploy.
3. HA: Einstellungen → Geräte & Dienste → MQTT → Neu laden. Sonst zeigt HA nach geänderter Zuordnung
   den alten Zustand.

## licht_trocken.json – Lichtlogik im Trockenlauf (Phase 2)

Generiert mit `python3 tools/gen_licht.py` aus `logic.yaml`, `master_*.csv`, `parameters_referenz.md`
und `tools/licht_logik.js`. **Enthält keine Modbus- und keine DMX-Nodes, kann also nichts schalten.**
Voraussetzung: Lese-Spiegel läuft (gleicher Broker-Config-Node). Import, Deploy, fertig.

| Topic | Inhalt |
|---|---|
| `haus/trocken/licht/soll/<licht>` | berechnete Helligkeit 0–100 (retain) |
| `haus/trocken/licht/entscheidung` | letzter Auslöser und Aktion |
| `haus/trocken/licht/vergleich/<licht>` | Soll gegen echtes Relais, 4 s nach der letzten Änderung |
| `haus/trocken/licht/abweichung` | letzte Abweichung |
| `haus/trocken/licht/zaehler` | Übereinstimmungen und Abweichungen seit dem letzten Deploy |

In HA: Gerät „Licht-Trockenlauf“ mit vier Sensoren. Nach einer Abweichung übernimmt die Logik den echten
Zustand, damit sich ein Fehler nicht fortpflanzt.

**Automatik innen:** VR Dimlight, WZ Licht Gang und WCö Dimlight schalten per Bewegung bzw. Kontakt mit Nachlauf
(`innenlicht_automatik` in `logic.yaml`, aus der Aufzeichnung gemessen). Bis zum ersten eigenen Auslöser nach
einem Deploy steht im Vergleich „Automatik (Anlauf)“, das zählt nicht.

**Grenzen:** Reine DMX-Lichter lassen sich nicht zurücklesen, dort fehlt der Vergleich. Außenlicht nach Bewegung/Lux
ist noch nicht abgebildet, weil die Wetterstation noch nicht angebunden ist. Abweichungen an [A] Tor, [A] Eingang,
[A] Esszimmer und [A] Terrasse L.R. werden angezeigt, aber nicht gezählt. Schaltet jemand direkt
in NEXT, erscheint das als Abweichung.

**Annahmen** (der Export nennt nur Ziele, nicht Start/Stopp):
- Taste 1 = ein bzw. nächste Szene, Taste 2 = aus und Szenenfolge zurücksetzen.
- `licht_ein` = 100 %, `licht_szene_ein` = Einschalt-Helligkeit aus `parameters_referenz.md`.
- Dimmen: 0–100 % in 4 s, Untergrenze 5 %.

Kinderzimmer K1/K2: Kurzdruck schaltet immer 100 % (Paul 2026-12-27). Stufen lassen sich später in
`tools/licht_logik.js` unter `stufen` ergänzen.

## wetterstation.json – Elsner P03/3-RS485 basic (nur mithören)

Generiert mit `python3 tools/gen_wetter.py`. Die Station sendet jede Sekunde ein Telegramm mit Prüfsumme.
Der Flow hat keinen seriellen Ausgang und sendet nie auf den Bus, NEXTos kann parallel weiterlesen.

| Topic | Inhalt |
|---|---|
| `haus/wetter/station` | JSON alle 10 s, bei Wechsel von Regen oder Dämmerung sofort (retain) |
| `haus/wetter/status` | `online` / `offline` (kein gültiges Telegramm seit 10 s) |

In Node-RED steht zusätzlich jede Sekunde `global.wetter` bereit (für Windalarm und Außenlicht).
Wer das benutzt, muss das Alter über `zeit` prüfen, sonst rechnet er bei einem Ausfall mit alten Werten.
Tageslicht endet bei 999 lx, darüber gelten die Sonnenwerte in Schritten von 1000 lx.

**Lokal getestet (2026-12-27)** mit den echten Images von Node-RED und Mosquitto an einer simulierten Station:
Messwerte, defektes Telegramm, Ausfall, Adapter fehlt beim Start, Adapter später angesteckt.
Am Pi und in Home Assistant **ungetestet**.

### Einrichten, sobald Adapter 2 da ist

1. Adapter 2 am Pi anstecken, dann `ls -l /dev/serial/by-id/`. Es müssen **zwei** Einträge erscheinen.
   Bei nur einem haben beide Adapter dieselbe Seriennummer: melden, nicht weitermachen.
2. A und B parallel zur Wetterstation anklemmen (next.controller Klemme 3 = A, 2 = B) und prüfen:
   `sudo python3 tools/rs485_test.py elsner --port /dev/serial/by-id/<Name von Adapter 2>` → „EMPFANG OK“.
3. Portainer → Stack `nodered` → Variable `RS485_WETTER` = `/host-dev/serial/by-id/<Name von Adapter 2>`
   → Pull and redeploy (Node-RED startet neu).
4. Node-RED → Palette verwalten → Installieren: `node-red-node-serialport` (getestet mit 2.1.1).
5. `wetterstation.json` importieren, Deploy. Der Broker `mosquitto` ist schon vorhanden.
6. Prüfen: „Telegramm prüfen“ zeigt nach 10 s einen grünen Punkt, HA zeigt unter MQTT das Gerät „Wetterstation“.
   „Telegramme je 10 s“ sollte 9–10 sein, „Verworfene Byte“ nicht laufend steigen.

## zaehler_mithoeren.json – 3x Schneider iEM3155 (nur mithören)

Generiert mit `python3 tools/gen_zaehler.py`. NEXTos fragt die Zähler ab, der Flow liest Fragen und Antworten
mit. Er hat keinen seriellen Ausgang und sendet nie. **Nach dem Umstieg kommen keine Werte mehr**, dann muss
Node-RED selbst abfragen.

| Topic | Inhalt |
|---|---|
| `haus/zaehler/heizung`, `…/hauptzaehler`, `…/warmwasser` | JSON alle 10 s: Leistung, Strom (alle 10 s frisch), Energie, Spannung (alle 60 s frisch). Nicht retained |
| `haus/zaehler/<name>/status` | `online` / `offline` (Leistung älter als 60 s oder Energie älter als 5 min) |

Telegraf schreibt die Werte von selbst nach `raw.zaehler`.

**Getestet:** Mithören am echten Bus mit `rs485_test.py mithoeren` (2026-12-27, 0 Byte unlesbar). Der Flow selbst lief
nur lokal im echten Node-RED-Image an simuliertem Verkehr, am Pi und in Home Assistant ist er **ungetestet**.

### Einrichten

1. Portainer → Stack `nodered` → Pull and redeploy (Node-RED startet neu). Der Zugriff auf den Adapter ändert sich dabei.
2. Node-RED → Palette verwalten → Installieren: `node-red-node-serialport` (getestet mit 2.1.1).
3. `zaehler_mithoeren.json` importieren, Deploy. Der Broker `mosquitto` ist schon vorhanden.
4. Prüfen: Nach spätestens 70 s zeigt „Zählerantworten lesen“ einen grünen Punkt und „3 von 3 online“.
   In HA erscheinen unter MQTT „Hauptzähler“, „Zähler Heizung“ und „Zähler Warmwasser“.

Läuft der Flow, `rs485_test.py` nicht mehr am selben Adapter starten: Beide würden sich die Daten gegenseitig wegnehmen.

## musik.json – Tutondo-Zentrale (sendet UDP)

Generiert mit `python3 tools/gen_musik.py` aus `logic.yaml`, `master_taster.csv` und `tools/musik_logik.js`.
Protokoll und Teststand: `docs/tutondo.md`. Bedienung aus HA wirkt sofort, NEXTos kann parallel laufen.
**Wandtaster laufen nur im Trockenlauf**, bis `taster_aktiv` auf `true` steht. Vorher würde jeder Druck doppelt wirken.

| Topic | Inhalt |
|---|---|
| `haus/aktion/musik` | Befehl `{"zone":2,"befehl":"lauter"}`: `ein`, `aus`, `umschalten`, `lauter`, `leiser`, `quelle_weiter`, `stumm`, `laut`, mit `"wert"`: `lautstaerke` 0–80, `quelle` 0–7. Nicht retained senden |
| `haus/musik/zone<n>` | `{"ein","stumm","lautstaerke","quelle"}`, Abfrage reihum, je Zone alle 1,8 s (retain) |
| `haus/musik/letzt/zone<n>` | gemerkte Lautstärke und Quelle, wird beim Einschalten wiederhergestellt (retain) |
| `haus/musik/status` | `online` / `offline` (keine Antwort seit 10 s) |
| `haus/trocken/musik/entscheidung` | letzter Musik-Taster und was er auslöst, `gesendet` = true/false |

**Lokal getestet (2026-12-27)** mit den echten Images von Node-RED und Mosquitto, dahinter eine Nachbildung der Zentrale mit den
am Pi gemessenen Antworten: alle Befehle, ungültige Befehle, Rampe, fehlendes Loslassen, Deploy während der Rampe, Ausfall.
Am Pi kamen ohne veröffentlichten UDP-Port 53280 keine Antworten an (2026-12-27), deshalb steht er in `docker-compose.yml`.
Mit dem Port läuft er am Pi, Bedienung aus HA von Paul bestätigt (2026-12-27).

**Letzter Zustand:** Schaltet eine Zone ein, egal ob über HA oder Wandtaster, setzt der Flow Lautstärke und Quelle auf den
letzten Stand. Beim Wandtaster kann das bis zu 2 s dauern. Wer direkt nach dem Einschalten verstellt, wird nicht
überschrieben. Lokal getestet mit einer Zentrale, die beim Ein- oder Ausschalten auf Startwerte zurückfällt,
am Pi von Paul bestätigt (2026-12-27).

### Einrichten

1. Portainer → Stack `nodered` → Pull and redeploy (Node-RED startet neu), damit UDP 53280 offen ist.
   Danach `musik.json` importieren, Deploy. Der Broker `mosquitto` ist schon vorhanden, keine neuen Paletten.
2. Prüfen: „Musik-Logik“ zeigt grün „Zentrale antwortet“. HA zeigt unter MQTT neun Geräte „Musik …“.
3. In HA je einmal testen: Ein/Aus, Lautstärke, Quelle, Stumm. Der Regler muss auf dem neuen Wert bleiben; springt er
   nach ein paar Sekunden zurück, hat die Zentrale den Befehl nicht übernommen.
4. Einen Musik-Taster drücken: „Letzter Musik-Taster“ (Gerät „Musik Zentrale“) nennt Taster, Zone und Aktion.

### Update eines schon importierten Musik-Flows

Tab „Musik (Tutondo)“ löschen, noch nicht deployen, neue `musik.json` importieren, dann Deploy.

Nach dem Umstieg: Inject „Musik-Einstellungen“ → `taster_aktiv` auf `true`, Deploy. Dort steht auch das Tempo beim Halten.
