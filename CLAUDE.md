# peterndocker – Hinweise für Claude

Raspberry Pi 5 (8 GB) für Pauls Bruder Peter. Ersetzt die alte Hausregelung
„Automation Next“ (NEXTos) durch Node-RED + Mosquitto + Home Assistant.
Persistente Daten unter `/srv/docker/<stack>`. Aufbau nach dem Muster von
`nali187/docker-stacks` (Pauls eigener Pi), Abweichungen sind unten genannt.

## Zuerst lesen

| Thema | Ort |
|---|---|
| Analyse der Altanlage (SSOT: I/O, Logik, Review) | `smarthomemigration/` – `master_*.csv` + `logic.yaml` sind die Quelle |
| Kritische Funde vor dem Start | `smarthomemigration/erkenntnisse_vor_start.md` |
| Umbau der Stacks Dez 2026 (Deploy-Reihenfolge) | `docs/umbau-2026-12.md` |
| Backup | `backup/README.md` |
| Musik: Tutondo per UDP, Befehle und Test | `docs/tutondo.md` |
| Browser-SSH einrichten | `docs/browser-ssh.md` |
| Trockenlauf aufzeichnen, Bericht, Lesezugriff für Claude | `docs/trockenlauf.md` |

## Architektur

```
Wago 750-352 (Modbus TCP) .201 Wohnung / .230 Garage   DIN-ODE Art-Net .205   2x USB-RS485 (Zähler, Wetterstation)
                         └──────────────── Node-RED ────────────────┘
                                              │ MQTT (Mosquitto, Login pflicht)
                       Home Assistant (Host-Netz) ◄─┴─► Telegraf ─► TimescaleDB ─► Grafana
```

- Node-RED und HA reden **nur über MQTT**. Topics: `haus/aktion/<domain>` (Befehle),
  `haus/zaehler/<zaehler>` (Zählerwerte, JSON, Vertrag in `telegraf/telegraf.conf`).
- **Node-RED besitzt beide RS485-Adapter allein.** Adapter 1 (5A99022710) = Zählerbus, Adapter 2 = Wetterstation.
  Zugriff über `/host-dev/serial/by-id/…` (Variablen `RS485_ZAEHLER`, `RS485_WETTER`), damit Node-RED auch ohne Adapter startet.
- **Zählerbus: vom Pi aus nicht senden, solange NEXTos dort abfragt** (Adapter hängt parallel). An der Wetterstation nie senden.
- HA läuft mit `network_mode: host` (Discovery). MQTT dort: `127.0.0.1:1883`.

## Sicherheitsregeln (Hausregelung!)

- **Node-RED nie stoppen, ohne es anzukündigen**: Der Koppler-Watchdog ist auf beiden Wagos
  aus (ausgelesen 2026-12-27), Ausgänge bleiben bei einem Ausfall vermutlich stehen, auch fahrende
  Raffstores. Vor dem Schreibbetrieb klären (`erkenntnisse_vor_start.md`). Das Backup stoppt Node-RED und HA deshalb nie.
- **Nie zwei schreibende Modbus-Master** auf denselben Wago (Parallelbetrieb mit NEXTos nur lesend).
- Raffstore Auf/Ab und Tor nie gleichzeitig. Verriegelung in Node-RED, nicht nur in der UI.
- Was hier nicht getestet werden kann (alles mit Docker/Hardware), als **ungetestet** kennzeichnen
  und mit einem Prüfschritt übergeben, der ein eindeutiges Ergebnis zeigt.

## Deploy

- Stacks über Portainer (Git-Repo, Branch `main`, **„Enable relative path volumes“**, sonst
  fehlen `mosquitto.conf`, `telegraf.conf`, Grafana-Provisioning und das TimescaleDB-Init-Skript).
- Portainer selbst läuft als Host-Compose (`portainer/`), nicht über Portainer.
- Grafana nach Redeploy neu starten (hängt sonst am gelöschten Repo-Ordner).
- `backup/` ist kein Stack, sondern systemd auf dem Host.
- Jeder Service hat `logging: max-size 10m, max-file 3`. Grund: Am 2026-12-16 war das RAID
  (469 GB) voll, weil HA 385 GB ins unbegrenzte Docker-Log geschrieben hatte. Neue Stacks immer mit Limit.
- Images sind gepinnt. Updates = Tag im Repo ändern. TimescaleDB-Update braucht danach
  `ALTER EXTENSION timescaledb UPDATE;`.

## Secrets

Nie ins Repo. Stack-Variablen in Portainer, Backup-Konfiguration unter `/etc/pi-backup/`,
Mosquitto-Passwortdatei unter `/srv/docker/mosquitto/auth/passwd`. Im Repo nur `*.example`.
Originale bei Paul in Bitwarden. Nie Ausgaben anfordern, die Passwörter oder Tokens zeigen.

## Arbeitsweise mit Paul

- Claude hat **keinen** Shell-Zugang zum Pi (Entscheidung 2026-12-16). Paul arbeitet per
  Browser-SSH (Cloudflare Access, gleicher Account wie docker-stacks) und Portainer.
- Befehle copy-paste-fertig, kleine Etappen, nach jeder Etappe Ausgabe zurückmelden lassen.
- Lange Jobs nicht im Vordergrund (Browser-SSH reißt ab): `systemctl start --no-block …`,
  Log mit `journalctl -u <unit> --no-pager -n 100`, nicht `-f`.
- Korrekturen an der Analyse immer synchron in `logik_review.md` **und** `logic.yaml`.
- Rückfragen nummeriert, Paul antwortet nummeriert.

## Stolperfallen (aus docker-stacks übernommen)

- `timescale/timescaledb` ohne `TS_TUNE_MEMORY`: `timescaledb-tune` bricht auf dem Pi ab.
- Bash mit `set -euo pipefail`: `grep` ohne Treffer in Pipeline/`$( … )` beendet still → `|| true`.
- systemd-Services haben kein `$HOME` → für restic `Environment=HOME=/root`.
- restic aus bookworm ist 0.14, neuere Optionen fehlen.
- Mosquitto 2.0: Passwortdatei muss 1883:1883 gehoeren (nicht root), sonst startet der Broker ohne Auth-Datei.

## Commits

Deutsch, mit Präfix nach Bereich: `backup: …`, `nodered: …`, `migration: …`.
