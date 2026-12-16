# Backup des Pi (restic)

Ersetzt Duplicati. Übernommen aus `docker-stacks/backup` (dort seit Dez 2026 im Betrieb),
angepasst: kein InfluxDB, dafür die Home-Assistant-Recorder-DB.
Läuft auf dem Host (nicht in Docker), täglich per systemd-Timer.

```
TimescaleDB ─ pg_dump ───────────────┐
Home Assistant ─ sqlite3-Backup ─────┤──► /srv/backup-staging ─┐
Grafana/Portainer ─ Kopie (Stop) ────┘                          ├─► restic ─► Hetzner Storage Box
/srv/docker (ohne Live-DB-Dateien) ────────────────────────────┘
```

- **Node-RED und Home Assistant werden nie gestoppt.** Node-RED schreibt die Wago-Ausgänge
  (Watchdog < 500 ms), ein Stopp hätte Folgen im Haus. Nur Grafana und Portainer sind für
  wenige Sekunden aus.
- Aufbewahrung: 7 täglich, 5 wöchentlich, 12 monatlich. Sonntags zusätzlich `prune` und
  `check` mit 5-%-Stichprobe.

| Datei | Zweck |
|---|---|
| `backup.sh` | Nächtlicher Lauf |
| `restore-test.sh` | Prüft den letzten Snapshot (TimescaleDB in Wegwerf-Container, HA-DB-Integrität) |
| `excludes.txt` | Was *nicht* als Datei gesichert wird |
| `*.env.example` | Vorlagen für `/etc/pi-backup/` (echte Dateien nie committen) |
| `systemd/` | Timer: Backup täglich 00:00, Restore-Test am 1. jedes Monats |

## Einrichtung (einmalig, ungetestet auf diesem Pi)

**Vorher klären:** Eigene Storage Box oder Unterkonto der bestehenden aus docker-stacks?
Empfehlung: **eigenes Unterkonto** mit eigenem SSH-Key und eigenem restic-Passwort.
Dann kann ein kompromittierter Pi nicht das Backup des anderen löschen.

1. Pakete: `sudo apt install restic rsync curl`
2. Konfiguration:
   ```bash
   sudo install -d -m 700 /etc/pi-backup
   cd ~/peterndocker/backup
   sudo install -m 600 backup.env.example        /etc/pi-backup/backup.env
   sudo install -m 600 repo-offsite.env.example  /etc/pi-backup/repo-offsite.env
   sudo sh -c 'umask 077; openssl rand -base64 32 > /etc/pi-backup/restic-password'
   ```
   **Restic-Passwort sofort in Bitwarden ablegen** (eigener Eintrag „Peter Pi restic“).
3. Storage Box: wie in `docker-stacks/backup/README.md` Abschnitt 4 (SSH-Key für root,
   `/root/.ssh/config` mit Host `storagebox`, dann `restic init`).
4. Erster Lauf + Restore-Test:
   ```bash
   sudo bash ~/peterndocker/backup/backup.sh
   sudo bash ~/peterndocker/backup/restore-test.sh
   ```
   Muss mit `Restore-Test OK.` enden.
5. Timer aktivieren. `PI_USER` in den Units durch den Benutzernamen auf dem Pi ersetzen:
   ```bash
   sed "s#/home/PI_USER#$HOME#" ~/peterndocker/backup/systemd/pi-backup.service | sudo tee /etc/systemd/system/pi-backup.service >/dev/null
   sed "s#/home/PI_USER#$HOME#" ~/peterndocker/backup/systemd/pi-backup-restoretest.service | sudo tee /etc/systemd/system/pi-backup-restoretest.service >/dev/null
   sudo cp ~/peterndocker/backup/systemd/pi-backup*.timer /etc/systemd/system/
   sudo systemctl daemon-reload
   sudo systemctl enable --now pi-backup.timer pi-backup-restoretest.timer
   systemctl list-timers 'pi-backup*'
   ```
6. Duplicati: nach dem ersten erfolgreichen Restore-Test Stack `duplicati` in Portainer löschen.

## Notfall: Pi neu aufsetzen (Kurzfassung)

1. Pi OS + Docker, `git clone https://github.com/nali187/peterndocker.git ~/peterndocker`.
2. restic, `/etc/pi-backup/` mit Passwort aus Bitwarden, dann
   `sudo -E restic restore latest --tag pi-backup --target /`.
3. Grafana/Portainer-Daten und HA-Recorder-DB zurück:
   ```bash
   sudo rsync -a /srv/backup-staging/grafana/   /srv/docker/grafana/data/
   sudo rsync -a /srv/backup-staging/portainer/ /srv/docker/portainer/data/
   sudo cp /srv/backup-staging/homeassistant/home-assistant_v2.db /srv/docker/homeassistant/config/
   ```
4. `docker network create homelab && docker network create cloudflared-net`, Portainer starten,
   Stacks deployen. TimescaleDB-Restore wie in `docker-stacks/backup/README.md` Schritt 6,
   **Telegraf erst danach starten**.
