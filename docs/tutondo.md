# Tutondo-Musikzentrale per UDP

Zentrale 192.168.0.210, UDP 53280, jeder Befehl sind 3 Byte: `[Befehl, Zone, Wert]`. Zonen und Räume stehen in
`smarthomemigration/logic.yaml` unter `tutondo`.

| Bytes | Wirkung | Quelle |
|---|---|---|
| `04 z 00` | aus | NEXT-Konfiguration |
| `04 z 02` | umschalten (an keinem Taster verwendet) | NEXT-Konfiguration |
| `05 z 00` / `06 z 00` | lauter / leiser | NEXT-Konfiguration |
| `0D z 00` | nächste Quelle | NEXT-Konfiguration |
| `04 z 01` | ein | App |
| `0F z v` | Lautstärke setzen, 0–80 | App |
| `13 z q` | Quelle setzen, 0–7 | App |
| `16 z 01` / `16 z 00` | stumm / laut | App |
| `32 z 00` | Zustand lesen, Antwort `32 . . . Flags Lautstärke Quelle` (Flags: 02 = ein, 04 = stumm) | App |
| `3D z 00` | Zonennamen lesen, Antwort ab Byte 5 Text | App |

„NEXT-Konfiguration“ ist im Haus in Betrieb. „App“ stammt aus dem Quelltext von
[Pisellino84/UdpNative](https://github.com/Pisellino84/UdpNative) (keine Herstellerunterlage).

**Am Pi getestet (2026-12-27):** Zustand und Namen aller 9 Zonen lesbar; nächste Quelle, lauter, leiser und aus an Zone 2.
Bedienung aus HA von Paul bestätigt (2026-12-27). **Nicht einzeln geprüft:** umschalten, stumm/laut.

- Die Zentrale antwortet nur an Port 53280, egal von welchem Port die Frage kam. Der Node-RED-Container muss ihn
  deshalb veröffentlichen. Vermutung: Sie antwortet von einem anderen Absenderport, dann hilft Dockers NAT allein nicht.
- „Nächste Quelle“ schaltet eine ausgeschaltete Zone ein und lässt die Quelle dabei unverändert.
- Ein Schritt lauter/leiser sind 3 Einheiten. Übliche Lautstärken liegen zwischen 40 und 65.

Die Befehle sind unabhängig vom Absender, NEXTos kann beim Testen weiterlaufen. Beim Nachbau der Taster gilt das
nicht: Solange NEXTos läuft, dürfen die Wandtaster in Node-RED nichts senden, sonst wirkt jeder Druck doppelt.

## Test vom Pi

```
cd ~/peterndocker && git pull
python3 tools/tutondo_test.py lesen
python3 tools/tutondo_test.py setzen --zone 2 quelle_weiter
```

`lesen` verändert nichts. `setzen` liest vorher und nachher und endet mit `ERGEBNIS: OK` oder `FEHLER`.
Seit der Node-RED-Container Port 53280 belegt, meldet das Skript „keine Antwort“. Zum Testen dann den Flow benutzen.

## Node-RED-Flow

`nodered/flows/musik.json`, Topics und Einrichtung in `nodered/flows/README.md`.

Halten der Taste (Wunsch Paul, 2026-12-27): In NEXTos gibt es pro langem Druck einen Schritt. Der Flow wiederholt
den Schritt alle 0,4 s bis zum Loslassen, höchstens 5 s lang.

Beim Einschalten stellt der Flow Lautstärke und Quelle vom letzten Mal wieder her (Wunsch Paul, 2026-12-27).

## Offen

- Quellen werden ein eigenes Projekt (Paul, 2026-12-27), bis dahin bleiben „Quelle 0–7“. Danach `quellen: [...]` (8 Einträge) unter `tutondo` in `logic.yaml` ergänzen und Flow neu erzeugen.
