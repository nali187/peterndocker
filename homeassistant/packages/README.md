# HA-Packages aus dem Repo

Einmalig in `/srv/docker/homeassistant/config/configuration.yaml` (auf dem Pi) ergänzen,
falls der Block `homeassistant:` schon existiert, nur die Zeile `packages:` darunter einfügen:

```yaml
homeassistant:
  packages: !include_dir_named packages
```

Dann in HA: Entwicklerwerkzeuge → YAML → **Konfiguration prüfen** → muss „Konfiguration gültig“
melden, erst danach **Neu starten**.

Regeln:
- Ein Package je Thema (`basis.yaml`, später z. B. `heizung.yaml`).
- Ein Schlüssel (z. B. `logger:`, `recorder:`, `http:`) darf nur **einmal** vorkommen,
  also nicht zusätzlich direkt in `configuration.yaml`. Sonst meldet die Prüfung einen Fehler.
- Keine Secrets. Geht nicht anders: `!secret name` und Wert in `/config/secrets.yaml` auf dem Pi.
