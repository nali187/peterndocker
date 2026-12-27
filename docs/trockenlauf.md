# Trockenlauf aufzeichnen und auswerten

Telegraf schreibt mit, was im Haus passiert und was die neue Logik geschaltet hätte. Nichts davon
greift in die Wagos ein. Daten in TimescaleDB, Schema `raw`, automatische Löschung nach 60 Tagen:

| Tabelle | Inhalt |
|---|---|
| `raw.io` | jede Zustandsänderung: Taster, Relais, Melder, Fenster, Temperaturen (Spalten koppler, modul, kanal, value). Unveränderte Werte höchstens alle 10 min |
| `raw.io_event` | Taster-Ereignisse kurz / lang / lang_ende |
| `raw.trockenlauf` | Entscheidungen und Soll/Ist-Vergleiche der neuen Logik (topic, value als JSON) |

Weil Taster **und** echte Relais aufgezeichnet werden, lässt sich auch später gebaute Logik (Raffstore,
Heizung) nachträglich gegen das Verhalten von NEXTos prüfen.

**Grenzen:** Reine DMX-Lichter und Außenlicht nach Bewegung haben keinen Vergleich. Nach einem Neustart
von Telegraf stehen die letzten Werte doppelt da (retained), der Bericht rechnet das heraus.
Während Telegraf steht, fehlen Daten.

**Datenschutz:** Die Aufzeichnung ergibt ein Bewegungsprofil der Bewohner. Peter soll davon wissen.
Backups enthalten die Daten auch nach den 60 Tagen, bis sie dort ausrotieren.

Lokal getestet (2026-12-27) mit den echten Images von Mosquitto, Telegraf, TimescaleDB und Grafana sowie
Node-RED gegen simulierte Wagos. Etappe 1 läuft auf dem Pi seit 2026-12-27 13:18.
Etappe 2 ist auf dem Pi **ungetestet**.

## Etappe 1 – Aufzeichnung starten

1. Portainer → Stack `telegraf` → **Pull and redeploy**, danach den Container `telegraf` neu starten
   (sonst kann er noch die alte Datei benutzen). Node-RED bleibt unberührt.
2. Nach etwa einer Minute einmal ein Licht am Taster schalten, 10 Sekunden warten, dann per SSH:

   ```bash
   cd ~/peterndocker && git pull && bash tools/trockenlauf_bericht.sh
   ```

   Erwartet: unter „Aufzeichnung“ stehen `io` und `trockenlauf` mit Zeilen und aktueller Uhrzeit.
   Kommt `relation "raw.io" does not exist`: `docker logs telegraf --tail 20` melden.

Ab hier läuft alles von selbst. Der Bericht (Standard 7 Tage, sonst Zahl anhängen) enthält keine Passwörter.

## Etappe 2 – Lesezugriff für Claude (optional)

Weg wie im Projekt Home: Claude → Cloudflare-Tunnel → Grafana-API → DB-Rolle `claude_ro` (nur lesen, 30 s Limit).
**Reihenfolge einhalten**, sonst startet Grafana nicht.

1. Grafana → Administration → General → Organizations → New org: `Claude`. Sie muss **ID 2** haben, sonst melden.
   Erledigt 2026-12-27.
2. Datenquelle liegt in `grafana/provisioning/datasources/timescaledb-claude.yaml`. Erledigt 2026-12-27.
3. Bitwarden: Passwort mit 32 Zeichen, nur Buchstaben und Ziffern. Portainer → Stack `grafana` → Variable
   `CLAUDE_DB_PASSWORD` → Pull and redeploy → Container `grafana` neu starten.
4. Rolle anlegen (zeigt das Passwort nicht an), erwartet `t | t | f`:

   ```bash
   cd ~/peterndocker && git pull
   docker exec -i timescaledb psql -U postgres -d home -v ON_ERROR_STOP=1 \
     -v pw="$(docker exec grafana printenv CLAUDE_DB_PASSWORD)" < timescaledb/sql/30_rolle_claude.sql
   ```
5. Grafana, Organisation auf `Claude` umschalten → Administration → Users and access → Service accounts:
   `claude-api`, Rolle Viewer, Token erzeugen, in Bitwarden speichern.
6. Cloudflare: Hostname `grafanapeter.newfarmer.cc` im Tunnel auf `http://grafana:3000`. **Vorher** eine Access-Anwendung für den Hostnamen
   anlegen: Policy Allow nur Paul, dazu Policy **Service Auth** mit einem Service-Token. So ist die Login-Seite
   nicht öffentlich.
7. claude.ai → Project settings → Environment → Cloud-Umgebung: Hostname unter Allowed domains, dann über das
   Zahnrad als Network secrets für den Hostnamen: `Authorization` = `Bearer <Grafana-Token>`,
   `CF-Access-Client-Id`, `CF-Access-Client-Secret`. Werte nie in den Chat. Eine neue Sitzung übernimmt sie.

Abschalten: Token des Service-Kontos in Grafana löschen.
