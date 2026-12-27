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
[Pisellino84/UdpNative](https://github.com/Pisellino84/UdpNative) (keine Herstellerunterlage) und ist an dieser
Anlage **ungetestet**. `04 z 00` und Port stimmen in beiden Quellen überein.

Die Befehle sind unabhängig vom Absender, NEXTos kann beim Testen weiterlaufen. Beim Nachbau der Taster gilt das
nicht: Solange NEXTos läuft, dürfen die Wandtaster in Node-RED nichts senden, sonst wirkt jeder Druck doppelt.

## Test vom Pi

```
cd ~/peterndocker && git pull
python3 tools/tutondo_test.py lesen
python3 tools/tutondo_test.py setzen --zone 2 quelle_weiter
```

`lesen` verändert nichts. `setzen` liest vorher und nachher und endet mit `ERGEBNIS: OK` oder `FEHLER`.
Das Skript lief bisher nur gegen eine Nachbildung, die nach dem App-Quelltext gebaut ist.

## Offen

- Antwortet die Zentrale auf jeden Absenderport oder nur auf 53280? Bei „nur 53280“ muss der Node-RED-Container
  diesen UDP-Port veröffentlichen, sonst kommt kein Zustand an.
- Schaltet „nächste Quelle“ eine ausgeschaltete Zone ein? An den Tastern gibt es keinen eigenen Ein-Befehl.
- Wiederholt NEXTos „lauter/leiser“, solange die Taste gehalten wird, oder nur ein Schritt pro langem Druck?
