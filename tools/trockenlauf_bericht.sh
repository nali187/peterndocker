#!/usr/bin/env bash
# Bericht zum Trockenlauf aus TimescaleDB. Nur lesend. Aufruf auf dem Pi:
#   bash ~/peterndocker/tools/trockenlauf_bericht.sh [Tage, Standard 7]
set -euo pipefail
tage="${1:-7}"
[[ "$tage" =~ ^[0-9]+$ ]] || { echo "Tage muss eine Zahl sein" >&2; exit 1; }
docker exec -i timescaledb psql -U postgres -d home -X -q -v ON_ERROR_STOP=1 -v tage="$tage" -P pager=off <<'SQL'
SET timezone = 'Europe/Vienna';
\echo '== Aufzeichnung =='
SELECT 'io' AS tabelle, count(*) AS zeilen, min(time)::timestamp(0) AS von, max(time)::timestamp(0) AS bis
  FROM raw.io WHERE time > now() - make_interval(days => :tage)
UNION ALL SELECT 'trockenlauf', count(*), min(time)::timestamp(0), max(time)::timestamp(0)
  FROM raw.trockenlauf WHERE time > now() - make_interval(days => :tage);

-- DISTINCT: der Broker liefert den letzten Wert nach einem Telegraf-Neustart noch einmal
CREATE TEMP VIEW v AS
SELECT DISTINCT split_part(topic, '/', 3) AS gewerk, (value::jsonb->>'zeit')::timestamptz AS zeit,
       value::jsonb->>'licht' AS was, value::jsonb->>'soll' AS soll, value::jsonb->>'ist' AS ist,
       value::jsonb->>'ergebnis' AS ergebnis
  FROM raw.trockenlauf
 WHERE topic LIKE 'haus/trocken/%/vergleich/%' AND time > now() - make_interval(days => :tage);

\echo '== Vergleich je Licht =='
SELECT was, count(*) FILTER (WHERE ergebnis = 'gleich') AS gleich,
       count(*) FILTER (WHERE ergebnis = 'ABWEICHUNG') AS abweichung,
       count(*) FILTER (WHERE ergebnis LIKE 'Automatik%') AS automatik
  FROM v GROUP BY 1 ORDER BY abweichung DESC, 1;

\echo '== Abweichungen mit letztem Tastendruck davor (max. 60) =='
SELECT v.zeit::timestamp(0) AS zeit, v.was, v.soll, v.ist, e.ausloeser, e.sek_davor
  FROM v LEFT JOIN LATERAL (
    SELECT t.value::jsonb->>'ausloeser' AS ausloeser,
           round(extract(epoch FROM v.zeit - (t.value::jsonb->>'zeit')::timestamptz))::int AS sek_davor
      FROM raw.trockenlauf t
     WHERE t.topic = 'haus/trocken/' || v.gewerk || '/entscheidung'
       AND t.time BETWEEN v.zeit - interval '20 seconds' AND v.zeit + interval '1 second'
     ORDER BY t.time DESC LIMIT 1) e ON true
 WHERE v.ergebnis = 'ABWEICHUNG' ORDER BY v.zeit DESC LIMIT 60;
SQL
