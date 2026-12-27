# Erkenntnisse aus der NEXT-Konfiguration – vor dem Start

Vollständiger Tiefendurchgang der laufenden Konfiguration. Sortiert nach Auswirkung auf den Neuaufbau.

---

## 1. Safe-State / Watchdog — kritisch, hängt mit deinem Ursprungsproblem zusammen

> **Korrektur 2026-12-27, am Koppler ausgelesen (NEXTos lief):** Bei Wohnung und Garage ist der Koppler-Watchdog
> **nicht aktiv** (0x1000 Zeit = 0, 0x1001 Maske = 65535, 0x1006 Status = 0). Die 500 ms unten stammen aus der
> NEXT-Konfiguration und sind im Koppler nicht wirksam eingestellt. Folge: Fällt der Master aus, bleiben die Ausgänge
> vermutlich im letzten Zustand stehen (nicht getestet). Ein laufender Raffstore-Ausgang würde nicht abgeschaltet.
> Vor dem Schreibbetrieb entscheiden, ob der Watchdog aktiviert wird, und den Ausfall testen.

Die Wago-DO-Module (K10, K11, K56, K57, K15) haben einen **Modul-Watchdog von 500 ms**: Schreibt der Modbus-Master länger als 500 ms keine Ausgänge, fallen die Outputs in den konfigurierten Fault-State. NEXT füttert ihn durch Schreiben alle 100 ms (`pollinterval=100`).

**Konsequenz für Node-RED:** Dein neuer Stack *muss* mindestens alle 500 ms schreiben (besser 100 ms), sonst droppen Heizung, Licht, Raffstore selbsttätig. Ein hängender Flow oder ein zu langsamer Container löst genau das aus. Gleichzeitig ist dieser Watchdog deine **Sicherheitsnetz-Chance**: richtig konfiguriert bringt er bei Node-RED-Absturz die Ausgänge in einen definierten Zustand. Controller-Parameter: `apply_outs_on_reconnect=true`, `startmode=automatic`, `retrytostart=15000`.

→ Vor dem Cutover klären: Welcher Fault-State ist in den Wago-Modulen hinterlegt (Outputs halten / aus)? Das bestimmt das Verhalten bei Comms-Verlust.

---

## 2. Wärmepumpen-Steuerung (SG-Ready) — fast unsichtbar

Garage **K57 Kanal 1** treibt „Wärmepumpe Anheben EIN/AUS" (über einen Signalverzögerer). Das ist ein realer Schaltausgang an die Wärmepumpe (SG-Ready „Anheben"/Boost), gekoppelt an die PV-Überschuss-Logik. War in keiner der bisherigen Dateien als Ausgang sichtbar — gehört zwingend in die Migration, sonst verliert die WP ihre Überschuss-Anhebung.

---

## 3. Eingänge mit Sonderverhalten (keine simplen Taster)

- **Terrassentür-Verriegelung (korrigiert):** Ein Türkontakt (K54 Kanal 2, Raum EZ) soll den Raffstore „EZ Raff SW Tür" bei offener Tür hochfahren. Im Original **nicht** als eigener Fahrbefehl gelöst, sondern über den Windalarm-Mechanismus zweckentfremdet (`SETWINDALARM`-Eingang dieses einen Shutters) — weil Windalarm ohnehin „Raffstore hoch" bewirkt. Beim Nachbau **direkt** verdrahten (Tür offen → Auf), nicht über einen künstlichen Windalarm-Umweg.
- **Fenster-/Türkontakte → Logik-Gatter:** ~21 Kontakte (K53/K54) speisen ein AND-Gatter zu einem reinen Status „Fenster offen" — **keine** ausgehende Verbraucherlogik im Export gefunden, nur Anzeige.
- **Bewegungsmelder → Nachlauf:** Die 230-V-Eingänge (K14) und weitere speisen `signaldelayer` („GA/WZ/WCp ON/OFF delay") → bewegungsgetriggertes Licht mit Ausschaltverzögerung.

---

## 4. Heizung — Klarstellungen

- **Reiner Heizbetrieb:** Alle 11 Kreise stehen auf `mode=false` (Heizen). Die im Export sichtbaren Kühl-Sollwerte sind Vorlagen-Reste und **nicht aktiv**. Kein Kühlbetrieb.
- **Alle Kreise aktiv** (`activated=true`), `remanence=true` (Zustände bleiben über Neustart erhalten).
- **Sensor-Kalibrierung (Offsets) — unbedingt übernehmen:** SZ −1, BÜr −2, BÜg −2, WE +3. Ohne diese Offsets regelt die FBH um genau diesen Betrag falsch.
- Heizventile: K10 Kanal 1–11 (FBH-Stellantriebe). NO/NC nicht aus dem Export bestimmbar → an der Hardware prüfen (Thermoantriebe sind oft „stromlos zu"; das definiert das Verhalten bei Stromausfall/Frostschutz).

---

## 5. Audio — zwei Systeme

- **Tutondo** (192.168.0.210, UDP Port 53280) — wird von den Wandtastern („L"-/Radio-Tasten) gesteuert. Das ist das primäre Multiroom-System an den Tastern.
- **Squeezebox** (4 Zonen, .215–.218) — zusätzlich vorhanden.

→ Beim Nachbau: Die Taster-„Radio"-Funktion geht an Tutondo (UDP), nicht an die Squeezebox. Für Tutondo ist keine HA-Integration bekannt, das läuft über Node-RED und MQTT (`docs/tutondo.md`).

---

## 6. Externe Abhängigkeiten (IP-Karte) — der neue Stack muss alle erreichen

| Gerät | IP | Protokoll |
|---|---|---|
| Modbus-Koppler Wohnung | 192.168.0.201 | Modbus TCP 502 |
| Modbus-Koppler Garage | 192.168.0.230 | Modbus TCP 502 |
| DIN-ODE Art-Net Gateway | 192.168.0.205 | Art-Net (DMX) |
| Tutondo (Audio) | 192.168.0.210 | UDP 53280 |
| Squeezebox-Zonen | 192.168.0.215–218 | LMS |
| SunSpec-Wechselrichter | 192.168.0.180, .181 | Modbus/SunSpec |
| Schneider-Zähler | über Modbus-Gateway | Modbus |

→ Feste IPs: In der UDM SE als DHCP-Reservierungen sichern, damit sich nichts verschiebt. Der DIN-ODE liegt auf **.205** (nicht im Wohnungs-Koppler integriert).

---

## 7. Reservekapazität & Auffälligkeiten (gut zu wissen)

- **750-559 (4× Analog-Ausgang) in der Garage [Modul 9]:** vorhanden, aber **kein logischer Verbraucher im Export** gefunden → vermutlich ungenutzt/Reserve. Beim Inbetriebnehmen prüfen, ob real etwas dranhängt.
- **Freie Ausgänge:** K11 Kanal 8–16 (9× DO frei), K56 Kanal 12–15, K57 Kanal 2–16. Reserve für Erweiterungen.
- **Gekoppelter Ausgang:** K11 Kanal 7 schaltet **zwei** Lichter gleichzeitig (EZ Licht Decke + WZ Decke) über ein Relais — beim Nachbau nicht als zwei unabhängige Entitäten modellieren.
- **Außenbeleuchtung** („[A] …": Tor, Eingang, Terrasse, Ost) hängt komplett am Garagen-Koppler K56.

---

---

## 8. NEU beim erneuten Durchgang: Abend-/Saison-Automatik (nicht in der ursprünglichen Liste)

Beim vollständigen Auflösen der Logik-Gatter kam eine bisher unsichtbare Automatik zutage — Details siehe `logic.yaml` → `umwelt_automatik`, zum Abhaken in `logik_review.md`:

- **Automatische Abend-Beschattung:** Dämmerung + Uhrzeitfenster fährt WZ/EZ/KÜ-Blinds und PA-Raffstore automatisch herunter.
- **Saisonale Heizsteuerung:** Winteranfang/-ende schaltet den FBH-Zeitplan aktiv/inaktiv — erklärt die früher aufgefallenen überlappenden Zeiten im Scheduler FBH.
- **Sommer-Beschattungsausnahme:** Lux + Temperaturschwelle beeinflusst eine Ausnahmegruppe von Raffstoren.
- **Wärmepumpen-„Anheben" (SG-Ready):** realer Relaisausgang Garage K57.1, PV-Überschuss-getriggert — bisher nirgends dokumentiert, unbedingt migrieren.

**Wichtiger Vorbehalt:** Die Schwellwerte selbst sind sicher aus dem Export gelesen, aber die genaue Polung (z. B. ob „Lux < 10" oder „Lux > 10" den Zustand auslöst) ist aus den nackten LOWERBOUND/UPPERBOUND-Werten nicht zweifelsfrei ableitbar. Vor dem Nachbau am System verifizieren.

## Zusammenfassung der Handlungspunkte vor dem Start

1. Koppler-Watchdog ist aus (siehe 1.): Aktivierung entscheiden, Verhalten bei Ausfall des Masters testen.
2. WP-„Anheben"-Ausgang (K57.1) in die Migration aufnehmen.
3. Türkontakt EZ direkt verdrahten (nicht über Windalarm-Umweg); Fensterstatus ist reine Anzeige.
4. Sensor-Offsets (−1/−2/−2/+3) übernehmen.
5. Heizventil-Ruhelage bestätigt: stromlos zu.
6. Tutondo + Squeezebox als getrennte Audio-Integrationen einplanen.
7. Alle festen IPs in der UDM reservieren; DIN-ODE = .205.
8. 750-559 AO-Modul vor Ort auf tatsächliche Nutzung prüfen.
9. Abend-Beschattung, Heizsaison-Umschaltung und Sommer-Ausnahme nachbauen — Polung der Schwellen vorher verifizieren.
