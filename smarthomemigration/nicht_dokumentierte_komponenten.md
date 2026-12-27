# Nicht dokumentierte Komponenten – Abgleich Next-Export vs. io_mapping.csv / logic.yaml

Abgleich aller 534 Knoten aus dem NEXTos-Export gegen die bisher erstellten Dateien.
Ergebnis: Es fehlt ein **ganzes Subsystem (Energiemanagement / PV-Überschuss)** plus mehrere Automatiken.
Dein Gedächtnis zu „DMX 50–53 für Überschusseinspeisung" war korrekt.

---

## A. Energiemanagement / PV-Überschuss — KOMPLETT undokumentiert (wichtigster Block)

### A.1 DMX-Überschuss (deine DMX 50–53)
DMX-Gerät **„Überschuss"**, Basisadresse **50**, läuft über **denselben DIN-ODE** wie die Lichtdimmer:

| DMX-Kanal | Funktion |
|---|---|
| 50 | Überschuss L1 Warmwasser |
| 51 | Überschuss L2 Warmwasser |
| 52 | Überschuss L3 Warmwasser |
| 53 | Überschuss L1 Heizung (Heizungswasser) |

**Diese Kanäle fehlen in `io_mapping.csv`** — der Verteilerplan dokumentierte nur die 16 Licht-Dimmkanäle (DMX 10–37), nicht die Überschuss-Ausgänge.

### A.2 Regel-Logik (4× JavaScript „Heizstabregelung")
Modulieren die Heizstab-Leistung phasenweise nach PV-Überschuss:
- `Heizstabregelung Warmwasser L1` → DMX 50
- `Heizstabregelung Warmwasser L2` → DMX 51
- `Heizstabregelung Warmwasser L3` → DMX 52/53
- `Heizstabregelung Heizungswasser L1` → eigener Dimmer

**Regelgesetz** (aus dem Export rekonstruierbar): proportionaler Überschussregler.
`diff = Leistung − offset`, `percent = diff / powerDim · 100`, schrittweise nachgeführt.
Parameter (Warmwasser L1): `offset = −50 W`, `powerDim = −1000 W` (Dimmerleistung bei 100 %), `factor = 40`.
Eingang `power`: > 0 = Einspeisung, < 0 = Netzbezug.

Rückmeldung über Analogsensoren: `L1/L2/L3 Warmwasser Dimmer Leistung`, `L1 Heizungswasser Dimmer Leistung`.

### A.3 Wärmepumpe / Smart-Grid (twostepcontroller)
- `Schwellwertschalter 0W L3 Smart Grid`
- `Wärmepumpe Anheben Schwellwertschalter`
- `Schwellwertschalter 100% WW Dim L1 L2 L3`
- `Schwellwertschalter Haupt −30`

### A.4 Erzeugung & Messung
- Energie-Management-Server, 2 PV-Anlagen („Haus", „Neue Anlage")
- 2× **SunSpec-Wechselrichter** (Modbus) — `SunSpec [Wechselrichter]`, `SunSpec`
- 3× **Schneider iEM3155**-Zähler über Modbus-Gateway: Hauptzähler, Heizung, Heizpatrone Warmwasser
- Messpunkte: Leistung Hauptzähler / Heizungszähler / Wechselrichter, Energie Import, Strom

> Hinweis: Das ist ein **iEM3155** (3 Stück), nicht iEM3100 wie früher angenommen.

---

## B. Wetter / Sonne / Beschattungs- & Lichtautomatik — undokumentiert

- **Elsner PO3-3** Wetterstation (Wind, Regen, Sonne, Temperatur, Dämmerung) — speist u. a. den Windalarm
- **Suntracker** (Sonnenstandsberechnung) — für Beschattung
- 2× **Daylight control** (Gang, WC privat) — tageslichtabhängiges Licht
- **Lichttimer** (Terrasse)
- Schwellwertschalter: `Lux Dämmerung`, `Lux Sommer Süd`, `SZ Lux Ost`, `Uhrzeit 1–3`, `Winteranfang`, `Winterende` — saisonale/tageslicht-/zeitabhängige Automatik (treibt vermutlich Raffstore & Heizmodus)

---

## C. Audio — in Chat erwähnt, nicht in den Dateien

- 4× **Squeezebox-Zonen**: 192.168.0.215 / .216 / .217 / .218
- Die „Radio"-Taster steuern nicht die Squeezebox, sondern die Tutondo-Zentrale (genericudp, `docs/tutondo.md`)

---

## D. Weitere Aktoren & Zeitsteuerung — undokumentiert

- **Türöffner „Glocke"** (dooropener) + Digital-Aktor
- 2× **QuartzSchedule „Timer"** + 2× timenotifier (HH/MM) — **zusätzlich** zu den 4 AdvancedSchedulern in `logic.yaml`
- Hilfslogik: 17× bitlogic, 7× signaldelayer, 1× counternode (interne Verknüpfungen)

---

## E. System/Infrastruktur — kein Nutzerverhalten (Vollständigkeit halber)

NTP-Updater, Email-Notifier, HTTP-Server/-Client, H2-Datenbank, 2× SerialPort, Autostart-Notifier, 2× DefaultUser, OldXmlRefNode/Page (alte UI-Referenzen).

---

## Bewertung & Konsequenz für die Migration

**Der Überschuss-/PV-Block ist der folgenreichste Fund.** Er ist:
- **nicht trivial** — ein echter Regelkreis, der bis ~3 kW Heizstablast (3× ~1 kW WW + Heizung) phasenweise nach PV-Überschuss moduliert, plus Wärmepumpen-Smart-Grid-Interaktion;
- **nicht in den bisherigen Dateien** — weder die DMX-50-53-Ausgänge (fehlen in io_mapping) noch die JS-Regelung (fehlt in logic.yaml);
- **fehleranfällig bei falscher Rekonstruktion** — eine schlechte Nachbildung führt zu Phasenüberlast, Netz-Pendeln oder verschenktem Eigenverbrauch.

Die gute Nachricht: Das Regelgesetz und alle Parameter stecken vollständig im Export, sind also rekonstruierbar.

**Empfehlung:** Diesen Block als **eigenen Migrations-Strang** behandeln (spät, nach Licht/Raffstore/Heizung stabil), nicht nebenbei. Vorschlag für die nächsten Schritte:
1. `io_mapping.csv` um die DMX-Ausgänge 50–53 (Überschuss) ergänzen.
2. `logic.yaml` um eine Sektion `energie:` erweitern (DMX-Mapping, JS-Reglerparameter, Zähler-/Wechselrichter-Quellen).
3. Wetter/Sonne/Dämmerung-Automatik dokumentieren (eigene Sektion `umwelt_automatik:`).
4. Audio-Zonen + Türöffner als kleine eigene Punkte ergänzen.
