# Smarthome-Neuaufbau – Cowork-Playbook

Migration von **Automation Next** auf **Raspberry Pi 5 / Docker → Node-RED + MQTT + Home Assistant**.
Quelle der Wahrheit für alle I/O: `io_mapping.csv` (340 Punkte, aus dem Verteilerplan extrahiert).

---

## 1. Zielarchitektur

```
        Wago 750 (Modbus TCP)          DIN-ODE (Art-Net/sACN)
                 │                              │
                 ▼                              ▼
        ┌─────────────────────── Node-RED (Container) ───────────────────────┐
        │  Modbus-Poll/Write · Taster-Entprellung · Event-Logik ·            │
        │  Raffstore-/Tor-Verriegelung · DMX-Ausgabe · M-Bus (RS232)         │
        └───────────────┬──────────────────────────────┬─────────────────────┘
                        │ publish state                │ subscribe commands
                        ▼                              ▲
                 ┌──────────── MQTT / Mosquitto (Container) ────────────┐
                        ▲                              │
                        │ subscribe state              │ publish commands
        ┌───────────────┴──────────────────────────────┴─────────────────────┐
        │  Home Assistant (Container): Entities (MQTT Discovery), UI/App,     │
        │  Szenen, Heizungslogik (PT1000), Zeitpläne, Historie, Alarmpanel    │
        └─────────────────────────────────────────────────────────────────────┘

Reverse Proxy (Caddy/Traefik) → Subdomains, TLS
Fernzugriff NUR über WireGuard (UDM SE) – keine offenen Ports.
```

**Trennprinzip:** Node-RED und HA reden ausschließlich über MQTT. Keine direkte HA↔Node-RED-Integration (würde die Grenze verwischen, die wir bewusst ziehen).

---

## 2. Rollen: was Cowork macht, was du machst

| Cowork (im Git-Repo) | Du (am Pi vor Ort) |
|---|---|
| docker-compose.yml, Container-Configs | `git pull` / `docker compose up` |
| Node-RED-Flows (JSON), Subflows, Logik | Deploy, physische Verifikation |
| HA-YAML, MQTT-Discovery-Definitionen | Verkabelung/Hardware, Modbus-IP |
| Mapping-Auswertung, Doku, Tests | Sicherheits-Checks an echter Last |

Cowork loggt sich **nicht** auf den Pi ein. Kein Chrome-Plugin für die Erstkonfiguration. Workflow = Cowork baut Artefakte → du deployst per Git/SCP.

---

## 3. Repo-Struktur (von Cowork anzulegen)

```
smarthome/
├── docker-compose.yml
├── .env.example
├── mosquitto/  (config, data, log)
├── nodered/
│   ├── flows.json
│   ├── settings.js
│   └── lib/            # Subflows: modbus-poll, taster-event, raffstore-interlock, dmx-out
├── homeassistant/
│   ├── configuration.yaml
│   ├── mqtt/           # Discovery- bzw. manuelle MQTT-Entities
│   ├── automations/    # Szenen, Heizung, Zeitpläne
│   └── lovelace/
├── reverseproxy/       # Caddyfile o. Traefik
├── data/
│   └── io_mapping.csv  # Single Source of Truth
└── docs/
    └── runbook.md      # Cutover, Rollback, sichere Defaults
```

---

## 4. VOR dem Build zu klären (INPUT REQUIRED)

Diese Punkte kann Cowork nicht erraten – ohne sie wird der Build falsch:

- **[Q1] Wago-Modbus:** IP des Kopplers, Register-Map. Du liest schon ein – exportiere die bestehenden Node-RED-Modbus-Nodes oder die Registerliste (FC, Adressen pro K-Modul). Welcher Koppler genau (750-352 / -362 / 880…)?
- **[Q2] Triac/Raffstore K15–K24+K59:** Laufen die über **Wago-Triac-Karten (Modbus)** oder über die **S1-DR DMX-Dimmer** (Foto)? Das entscheidet, ob Raffstore über Modbus oder DMX angesteuert wird. → Bitte je ein Foto der Triac-Karten im Verteiler + DMX-Adressliste aller S1-DR.
- **[Q3] DIN-ODE-Protokoll:** Art-Net, sACN (E1.31) oder ESP/Open-DMX? IP des DIN-ODE? Anzahl Universen.
- **[Q4] DMX-Patch:** Startadresse jedes S1-DR (Foto zeigt 010/012/020/022) → Zuordnung DMX-Kanal ↔ Zeile in `io_mapping.csv` (DMX_DIM / TRIAC).
- **[Q5] Taster-Logik:** Tasten sind tastend. Soll „Auf/Ab" tippen = Vollfahrt, halten = Schrittfahrt? Toggle-Verhalten Licht? „Haus Verlassen" = welche Szene genau?
- **[Q6] Alarm-Funktion:** Soll HA die Alarmkontakte (K53/K54) als echte Alarmanlage tragen, oder nur als Statusanzeige? (Reliability/Haftung – siehe §7.)
- **[Q7] M-Bus:** Welche Zähler/Register, in welche HA-Entities sollen sie?
- **[Q8] Heizung:** Regelt das System aktiv (PT1000 → Stellantrieb) oder nur überwachen? Sollwerte/Logik vom Altsystem bekannt?
- **[Q9] Automation-Next-Export:** Vorhanden? Wenn ja → liefert die Verknüpfungslogik (Taster→Ausgang, Szenen, Timings).

---

## 5. Phasenplan (Parallelbetrieb sicher)

> **Kernregel:** Modbus-TCP erlaubt paralleles *Lesen*, aber niemals zwei schreibende Master auf denselben Coils. Deshalb läuft Node-RED erst rein lesend, Cutover der Schreibseite ist hart.

**Phase 0 – Gerüst.** Container (Mosquitto, Node-RED, HA, Proxy) hochziehen, MQTT-Verbindung Node-RED↔HA testen. Noch keine echte I/O-Steuerung.

**Phase 1 – Read-only-Spiegel.** Node-RED liest alle Wago-Eingänge + Zustände **passiv** parallel zu Automation Next. Jeder I/O-Punkt wird gegen `io_mapping.csv` live verifiziert: Taster drücken → erscheint der erwartete Event? Ergebnis in eine Prüf-Checkliste. **Kein Schreiben.**

**Phase 2 – Logik trocken.** Taster-Events → geplante Aktionen werden in Node-RED berechnet und nur **geloggt/nach MQTT publiziert**, nicht an die Hardware geschrieben. HA-Entities + UI entstehen. Du vergleichst: würde das System das Richtige tun?

**Phase 3 – Cutover Schreibseite, raumweise.** Automation Next deaktivieren/abklemmen. Node-RED übernimmt das Schreiben – **gewerkeweise** (erst Licht eines Raums, dann Raffstore, zuletzt Tor/Heizung). Nach jedem Gewerk Funktions- und Sicherheitstest.

**Phase 4 – Heizung/Alarm/Szenen.** Erst wenn die Basis stabil ist.

**Rollback:** Altsystem bis Phase-3-Abschluss verkabelt belassen.

---

## 6. Cowork-Arbeitspakete (als Prompts ausführbar)

Jeweils einzeln in Cowork starten, in Reihenfolge:

1. **„Lege das Repo nach §3 an, schreibe docker-compose.yml für Mosquitto, Node-RED, Home Assistant, Caddy auf Pi 5 (arm64), mit Volumes auf dem RAID, und eine .env.example."**
2. **„Lies `data/io_mapping.csv`. Generiere pro Wago-Modul eine Node-RED-Modbus-Read-Gruppe (Adressen aus [Q1]) und einen Subflow `taster-event`, der tastende DI in Press-Events übersetzt und nach MQTT `haus/<verteiler>/<modul>/<kanal>` publiziert. Nur lesen."** (Phase 1)
3. **„Erzeuge aus `io_mapping.csv` die HA-MQTT-Discovery-Definitionen: Licht→light, Raffstore→cover, PT1000→sensor, Relais→switch, Alarmkontakte→binary_sensor."**
4. **„Baue den Subflow `raffstore-interlock`: gegenseitige Verriegelung Auf/Ab, Fahrzeit-Timeout, sichere Stellung bei Reboot. Schreiben noch deaktiviert (Phase 2)."**
5. **„Baue die DMX-Ausgabe-Subflow für [Q3]-Protokoll, Patch aus [Q4]."**
6. **„Schreibe `docs/runbook.md`: Cutover-Reihenfolge §5, sichere Defaults, Rollback, Verifikations-Checkliste pro I/O-Punkt."**

---

## 7. Safety & Verifikation (nicht überspringen)

- **Verriegelung in Logik:** Raffstore Auf/Ab und Tor Auf/Zu nie gleichzeitig. Im Subflow erzwingen, nicht nur in der UI.
- **Sichere Defaults bei Reboot/Stromausfall:** definierter Zustand (z. B. alle Triacs aus, Stellantriebe stromlos = ?). Mit USV abfedern.
- **Watchdog:** Node-RED-Liveness → bei Ausfall keine hängenden Ausgänge.
- **Alarmanlage (§4 Q6):** Ein DIY-HA-Stack ist keine zertifizierte Alarmzentrale. Wenn Sicherheit relevant ist, Alarmfunktion eigenständig halten und HA nur Status anzeigen lassen. Bewusst entscheiden.
- **Verifikation jedes Punkts:** Phase 1 liefert eine Checkliste 340/340 – kein Cutover für ein Gewerk, dessen Eingänge nicht 100 % verifiziert sind.
- **Backup:** Repo in Git, HA-Snapshots automatisiert, MQTT-Retain bewusst setzen.

---

## 8. Netzwerk/Zugriff

Erstinbetriebnahme lokal im LAN. Danach Subdomains via Reverse Proxy mit TLS, Erreichbarkeit **nur** über WireGuard (UDM SE). Keine Portfreigaben für HA/Node-RED ins Internet.
