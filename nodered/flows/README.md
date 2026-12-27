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
| Watchdog-Konfig | FC3 0x1000–0x1002 | nur per Knopf | Debug-Seitenleiste |

Ereignisse gibt es nur für Taster. Kontakte (Fenster, Tür) liefern nur den Zustand.
Fensterkontakte (K53.7–K54.8 außer Tür K54.2): In MQTT gilt ON = geschlossen, OFF = offen (Rohwert). HA zeigt sie als
„Offen“/„Geschlossen“ (Discovery dreht die Werte). Getestet ist K54.8, die übrigen sind angenommen.
Tür-/Torkontakte bleiben An/Aus, bis ihre Polarität geprüft ist.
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
