# Master – Funktion ↔ physischer Kanal ↔ Modbus/DMX-Adresse

Join aus Verhalten (logic.yaml) + physischer Bindung (Export) + Adressen (aus NEXT-Konfiguration).
Maschinenlesbar: `master_aktoren.csv`, `master_taster.csv`. Parameter bleiben in `logic.yaml`.

## Koppler / Busse
| Bus | Adresse | Layout |
|---|---|---|
| Modbus Wohnung | 192.168.0.201 | 750-352, DI 0–137 / DO-Coils 0–51 / AI 0–7 |
| Modbus Garage | 192.168.0.230 | 750-352, DI 0–87 / DO-Coils 0–33 / AI 0–3 / AO 0–3 |
| DMX / Art-Net | DIN-ODE .205 | Licht 10–13, 20–23, 40–47 · Überschuss 50–53 |

> **Adressen** aus der Klemmenreihenfolge der laufenden NEXT-Konfiguration; DMX aus Device-Basisadressen.

## Offene Punkte

- **Garage 750-559 (4× AO):** kein Verbraucher im Export gefunden. Vor Ort verifizieren.
- **2 Aktoren ohne Kanal:** „Digital actuator" (generisch) und „Jalousie" (virtuelle Lux-Gruppe).
- **DMX:** „Pur-LED 30-37" liegt real auf Kanälen 40–47 (Name irreführend).
- **Watchdog-Fault-State** der Wago-Klemmen: nicht im Export, an Hardware verifizieren (siehe erkenntnisse_vor_start.md).

## Aktoren (Ausgänge)

### Licht
| Funktion | Ausgabe | Modul | Kanal | Bus/Adresse | DMX-Device | Gesteuert von |
|---|---|---|---|---|---|---|
| SZ Licht Decke | DMX |  | 10 | Art-Net 10 | Light-Putter 10-13 | Gruppe:SZ Dimlight group LED Bett, LED Komode, Licht Decke | Szene:SZ Licht 1 | Szene:SZ Licht 2 | Gruppe:ALL/Home Dimlight group |
| SZ LED Stripes Bett | DMX |  | 40 | Art-Net 40 | Pur-LED 30-37 | Gruppe:SZ Dimlight group LED Bett, LED Komode, Licht Decke | Szene:SZ Licht 1 | Szene:SZ Licht 2 | Gruppe:ALL/Home Dimlight group |
| SZ LED Stripes Komode | DMX |  | 41 | Art-Net 41 | Pur-LED 30-37 | Gruppe:SZ Dimlight group LED Bett, LED Komode, Licht Decke | Szene:SZ Licht 1 | Szene:SZ Licht 2 | Gruppe:ALL/Home Dimlight group |
| K1 Licht Decke | DMX |  | 11 | Art-Net 11 | Light-Putter 10-13 | K1-H links/lang_1 | K1-H links/lang_2 | K1-H links/lang_stop | K1-H links/kurz_2 | K1-B links/lang_1 | K1-B links/lang_2 | K1-B links/lang_stop | K1-B links/kurz_2 | Seq:K1 Impulsesequence | Seq:K1 Impulsesequence | Gruppe:ALL/Home Dimlight group |
| K2 Dimlight | DMX |  | 12 | Art-Net 12 | Light-Putter 10-13 | K2 H links/lang_1 | K2 H links/lang_2 | K2 H links/lang_stop | K2 H links/kurz_2 | K2 B links/kurz_2 | K2 B links/lang_1 | K2 B links/lang_2 | K2 B links/lang_stop | Seq:K2 Impulsesequence | Seq:K2 Impulsesequence | Seq:Sequenz | Seq:Sequenz | Gruppe:ALL/Home Dimlight group |
| GA Dimlight | DMX |  | 13 | Art-Net 13 | Light-Putter 10-13 |  |
| BA Licht Decke | DMX |  | 23 | Art-Net 23 | Light-Putter 20-23 | Gruppe:BA Dimlight group Licht Decke, LED Stripes Bade/Dusche | Szene:BA Licht 1 | Szene:BA Licht 2 | Gruppe:ALL/Home Dimlight group |
| BA LED Stripes Badewanne | DMX |  | 45 | Art-Net 45 | Pur-LED 30-37 | Gruppe:BA Dimlight group Licht Decke, LED Stripes Bade/Dusche | Szene:BA Licht 1 | Szene:BA Licht 2 | Gruppe:ALL/Home Dimlight group |
| BA LED Stripes Dusche | DMX |  | 44 | Art-Net 44 | Pur-LED 30-37 | Gruppe:BA Dimlight group Licht Decke, LED Stripes Bade/Dusche | Szene:BA Licht 1 | Szene:BA Licht 2 | Gruppe:ALL/Home Dimlight group |
| WCp Dimlight | DMX |  | 20 | Art-Net 20 | Light-Putter 20-23 |  |
| KÜ LED Stripes Decke | DMX |  | 43 | Art-Net 43 | Pur-LED 30-37 | Gruppe:KÜ Dimlight group | EZ 1R-O rechts/kurz_1 | EZ 1R-O rechts/kurz_2 | EZ 1R-O rechts/lang_stop | EZ 1R-O rechts/lang_2 | EZ 1R-O rechts/lang_1 | Gruppe:WZ/EZ Dimlight group Licht Decke WZ/EZ, Stripes KÜ | Szene:WZ/EZ Licht 1 | Szene:WZ Licht TV | Gruppe:WZ/EZ/KÜ ALL Dimlight group | Szene:WZ Licht Lesen | Gruppe:ALL/Home Dimlight group |
| EZ Licht Decke | DMX |  | 22 | Art-Net 22 | Light-Putter 20-23 | EZ 1R-M links/kurz_1 | EZ 1R-M links/kurz_2 | EZ 1R-M links/lang_stop | EZ 1R-M links/lang_2 | EZ 1R-M links/lang_1 | Gruppe:WZ/EZ Dimlight group Licht Decke WZ/EZ, Stripes KÜ | Szene:WZ/EZ Licht 1 | Szene:EZ Licht 2 | Szene:WZ Licht TV | Gruppe:WZ/EZ/KÜ ALL Dimlight group | Szene:WZ Licht Lesen | Gruppe:ALL/Home Dimlight group |
| EZ LED Stripes Decke | DMX |  | 42 | Art-Net 42 | Pur-LED 30-37 | EZ 1R-M rechts/kurz_1 | EZ 1R-M rechts/kurz_2 | EZ 1R-M rechts/lang_1 | EZ 1R-M rechts/lang_2 | EZ 1R-M rechts/lang_stop | Gruppe:WZ/EZ Dimlight group Licht Decke WZ/EZ, Stripes KÜ | Szene:WZ/EZ Licht 1 | Szene:WZ Licht TV | Gruppe:WZ/EZ/KÜ ALL Dimlight group | Szene:WZ Licht Lesen | Gruppe:ALL/Home Dimlight group |
| WZ Decke | DMX |  | 21 | Art-Net 21 | Light-Putter 20-23 | EZ 1R-U links/kurz_1 | EZ 1R-U links/kurz_2 | Szene:WZ/EZ Licht 1 | Szene:WZ Licht TV | Gruppe:WZ/EZ/KÜ ALL Dimlight group | Szene:WZ Licht Lesen | Gruppe:ALL/Home Dimlight group |
| WZ LED Stripes Decke | DMX |  | 46 | Art-Net 46 | Pur-LED 30-37 | Gruppe:WZ Dimlight group Indirekt Fernsehen | Gruppe:WZ/EZ Dimlight group Licht Decke WZ/EZ, Stripes KÜ | Szene:WZ/EZ Licht 1 | Szene:WZ Licht TV | Gruppe:WZ/EZ/KÜ ALL Dimlight group | Szene:WZ Licht Lesen | Gruppe:ALL/Home Dimlight group |
| WZ LED Stripes Wand | DMX |  | 47 | Art-Net 47 | Pur-LED 30-37 | Gruppe:WZ Dimlight group Indirekt Fernsehen | Szene:WZ/EZ Licht 1 | Szene:WZ Licht TV | Gruppe:WZ/EZ/KÜ ALL Dimlight group | Szene:WZ Licht Lesen | Gruppe:ALL/Home Dimlight group |
| SZ Licht Bett links | WAGO | K10 | 12 | FC01/05 11 |  | SZ L2 links/kurz_2 | SZ L2 links/kurz_1 | Gruppe:ALL/Home Dimlight group |
| SZ Licht Bett rechts | WAGO | K10 | 13 | FC01/05 12 |  | SZ R1 rechts/kurz_1 | SZ R1 rechts/kurz_2 | Gruppe:ALL/Home Dimlight group |
| WCö Dimlight | WAGO | K10 | 14 | FC01/05 13 |  |  |
| WZ Licht Gang | WAGO | K10 | 15 | FC01/05 14 |  |  |
| BÜr Dimlight | WAGO | K10 | 16 | FC01/05 15 |  | BÜr 1 links/PRESSED1 | BÜr 1 links/PRESSED2 | Gruppe:ALL/Home Dimlight group |
| BÜg Dimlight | WAGO | K11 | 1 | FC01/05 16 |  | BÜg 1 links/PRESSED1 | BÜg 1 links/PRESSED2 | Gruppe:ALL/Home Dimlight group |
| KÜ Licht Decke | WAGO | K11 | 2 | FC01/05 17 |  | Gruppe:KÜ Dimlight group | EZ 1R-O links/kurz_1 | EZ 1R-O links/kurz_2 | Szene:WZ Licht TV | Gruppe:WZ/EZ/KÜ ALL Dimlight group | Szene:WZ Licht Lesen | Gruppe:ALL/Home Dimlight group |
| KÜ Spot Decke | WAGO | K11 | 3 | FC01/05 18 |  | Kü 2F-L links/PRESSED1 | Kü 2F-L links/PRESSED2 | Gruppe:KÜ Dimlight group | Szene:WZ Licht TV | Gruppe:WZ/EZ/KÜ ALL Dimlight group | Szene:WZ Licht Lesen | Gruppe:ALL/Home Dimlight group |
| BA Licht Spiegel rechts | WAGO | K11 | 4 | FC01/05 19 |  | Ba S rechts/PRESSED1 | Ba S rechts/PRESSED2 | Szene:BA Licht 2 | Gruppe:ALL/Home Dimlight group |
| BA Licht Spiegel links | WAGO | K11 | 5 | FC01/05 20 |  | Ba S links/PRESSED1 | Ba S links/PRESSED2 | Szene:BA Licht 2 | Gruppe:ALL/Home Dimlight group |
| EZ Licht Decke | WAGO | K11 | 7 | FC01/05 22 |  | EZ 1R-M links/kurz_1 | EZ 1R-M links/kurz_2 | EZ 1R-M links/lang_stop | EZ 1R-M links/lang_2 | EZ 1R-M links/lang_1 | Gruppe:WZ/EZ Dimlight group Licht Decke WZ/EZ, Stripes KÜ | Szene:WZ/EZ Licht 1 | Szene:EZ Licht 2 | Szene:WZ Licht TV | Gruppe:WZ/EZ/KÜ ALL Dimlight group | Szene:WZ Licht Lesen | Gruppe:ALL/Home Dimlight group |
| WZ Decke | WAGO | K11 | 7 | FC01/05 22 |  | EZ 1R-U links/kurz_1 | EZ 1R-U links/kurz_2 | Szene:WZ/EZ Licht 1 | Szene:WZ Licht TV | Gruppe:WZ/EZ/KÜ ALL Dimlight group | Szene:WZ Licht Lesen | Gruppe:ALL/Home Dimlight group |
| Ga Hauptlicht | WAGO | K56 | 1 | FC01/05 0 |  | Gruppe:ALL/Home Dimlight group | GA Vo-O links/lang_1 | GA Vo-O links/kurz_2 | GA PA-O links/PRESSED2 | GA PA-O links/lang_1 | GA Hi-O links/PRESSED2 | GA Hi-O links/lang_1 | Seq:GA Sequenz Hauptlicht | Seq:GA Sequenz Hauptlicht |
| [A] Esszimmer Dimlight | WAGO | K56 | 10 | FC01/05 9 |  | EZ 2T rechts/kurz_2 | Seq:[A] Esszimmer Sequenz Taster | Seq:[A] Esszimmer Sequenz Taster | Seq:[A] Esszimmer Sequenz Bewegung | Seq:[A] Esszimmer Sequenz Bewegung |
| [A] Terrasse L.R. Dimlight | WAGO | K56 | 11 | FC01/05 10 |  | Gruppe:[A] Terrasse L.M.R. Dimlight group |
| [A] Terrasse M Dimlight | WAGO | K56 | 16 | FC01/05 15 |  | WZ 3T-O rechts/kurz_2 | TE 1 links/kurz_2 | Gruppe:[A] Terrasse L.M.R. Dimlight group |
| GA Gehlicht | WAGO | K56 | 2 | FC01/05 1 |  | Gruppe:ALL/Home Dimlight group | GA Vo-O rechts/PRESSED2 | GA Vo-O rechts/lang_1 | GA PA-O rechts/PRESSED2 | GA PA-O rechts/lang_1 | GA Hi-O rechts/PRESSED2 | GA Hi-O rechts/lang_1 | Seq:GA Sequenz Gehlicht | Seq:GA Sequenz Gehlicht |
| WE Licht Decke | WAGO | K56 | 3 | FC01/05 2 |  | WE 1 links/PRESSED1 | WE 1 links/PRESSED2 | Gruppe:ALL/Home Dimlight group |
| PA Light Decke | WAGO | K56 | 4 | FC01/05 3 |  | Gruppe:ALL/Home Dimlight group | PA VR-O links/PRESSED2 | PA VR-O links/lang_1 | PA BA-L links/PRESSED2 | PA BA-L links/lang_1 | PA GA-O links/lang_1 | PA GA-O links/kurz_2 | Seq:Sequence | Seq:Sequence |
| TE Licht Decke | WAGO | K56 | 5 | FC01/05 4 |  | TE 1 links/PRESSED1 | TE 1 links/PRESSED2 | Gruppe:ALL/Home Dimlight group |
| VR Dimlight | WAGO | K56 | 6 | FC01/05 5 |  |  |
| [A] Ost Dimlight | WAGO | K56 | 7 | FC01/05 6 |  | GA Hi-U links/PRESSED2 | Seq:Ost Sequenz | Seq:Ost Sequenz |
| [A] Tor Dimlight | WAGO | K56 | 8 | FC01/05 7 |  | GA Vo-U links/kurz_2 | Seq:[A] Tor Sequenz Taster | Seq:[A] Tor Sequenz Taster | Seq:[A] Tor Sequenz Bewegung | Seq:[A] Tor Sequenz Bewegung |
| [A] Eingang Dimlight | WAGO | K56 | 9 | FC01/05 8 |  | Seq:[A] Eingang Sequenz | Seq:[A] Eingang Sequenz |

### Raffstore
| Funktion | Ausgabe | Modul | Kanal | Bus/Adresse | DMX-Device | Gesteuert von |
|---|---|---|---|---|---|---|
| Jalousie |  |  |  |  |  |  |
| SZ Raff SO | WAGO | K15 | 1 | FC01/05 32 |  | Gruppe:[WindA] ALL Blinds group bis auf Wohnzimmer | Gruppe:alle bis auf Kind 1-2 Raff  | Zeitplan:SZ Scheduler | Zeitplan:SZ Scheduler | SZ H2 rechts/kurz_1 | SZ H2 rechts/kurz_2 | SZ H2 rechts/lang_1 | SZ H2 rechts/lang_2 | SZ H2 rechts/lang_stop | SZ R2 links/kurz_1 | SZ R2 links/kurz_2 | SZ R2 links/lang_1 | SZ R2 links/lang_2 | SZ R2 links/lang_stop | SZ L1 rechts/kurz_2 | SZ L1 rechts/kurz_1 | SZ L1 rechts/lang_1 | SZ L1 rechts/lang_2 | SZ L1 rechts/lang_stop |
| SZ Raff SO | WAGO | K15 | 2 | FC01/05 33 |  | Gruppe:[WindA] ALL Blinds group bis auf Wohnzimmer | Gruppe:alle bis auf Kind 1-2 Raff  | Zeitplan:SZ Scheduler | Zeitplan:SZ Scheduler | SZ H2 rechts/kurz_1 | SZ H2 rechts/kurz_2 | SZ H2 rechts/lang_1 | SZ H2 rechts/lang_2 | SZ H2 rechts/lang_stop | SZ R2 links/kurz_1 | SZ R2 links/kurz_2 | SZ R2 links/lang_1 | SZ R2 links/lang_2 | SZ R2 links/lang_stop | SZ L1 rechts/kurz_2 | SZ L1 rechts/kurz_1 | SZ L1 rechts/lang_1 | SZ L1 rechts/lang_2 | SZ L1 rechts/lang_stop |
| K1 Raff SO | WAGO | K16 | 1 | FC01/05 34 |  | Gruppe:[WindA] ALL Blinds group bis auf Wohnzimmer | K1-H rechts/kurz_1 | K1-H rechts/kurz_2 | K1-H rechts/lang_1 | K1-H rechts/lang_2 | K1-H rechts/lang_stop | K1-B rechts/kurz_1 | K1-B rechts/kurz_2 | K1-B rechts/lang_1 | K1-B rechts/lang_2 | K1-B rechts/lang_stop |
| K1 Raff SO | WAGO | K16 | 2 | FC01/05 35 |  | Gruppe:[WindA] ALL Blinds group bis auf Wohnzimmer | K1-H rechts/kurz_1 | K1-H rechts/kurz_2 | K1-H rechts/lang_1 | K1-H rechts/lang_2 | K1-H rechts/lang_stop | K1-B rechts/kurz_1 | K1-B rechts/kurz_2 | K1-B rechts/lang_1 | K1-B rechts/lang_2 | K1-B rechts/lang_stop |
| K1 Raff SW | WAGO | K17 | 1 | FC01/05 36 |  | Gruppe:[WindA] ALL Blinds group bis auf Wohnzimmer | K1-H rechts/lang_1 | K1-H rechts/lang_2 | K1-H rechts/lang_stop | K1-H rechts/kurz_1 | K1-H rechts/kurz_2 | K1-B rechts/lang_1 | K1-B rechts/lang_2 | K1-B rechts/lang_stop | K1-B rechts/kurz_1 | K1-B rechts/kurz_2 |
| K1 Raff SW | WAGO | K17 | 2 | FC01/05 37 |  | Gruppe:[WindA] ALL Blinds group bis auf Wohnzimmer | K1-H rechts/lang_1 | K1-H rechts/lang_2 | K1-H rechts/lang_stop | K1-H rechts/kurz_1 | K1-H rechts/kurz_2 | K1-B rechts/lang_1 | K1-B rechts/lang_2 | K1-B rechts/lang_stop | K1-B rechts/kurz_1 | K1-B rechts/kurz_2 |
| K2 Raff S | WAGO | K18 | 1 | FC01/05 38 |  | Gruppe:[WindA] ALL Blinds group bis auf Wohnzimmer | K2 H rechts/lang_1 | K2 H rechts/lang_2 | K2 H rechts/lang_stop | K2 H rechts/kurz_1 | K2 H rechts/kurz_2 | K2 B rechts/lang_1 | K2 B rechts/lang_2 | K2 B rechts/lang_stop | K2 B rechts/kurz_1 | K2 B rechts/kurz_2 |
| K2 Raff S | WAGO | K18 | 2 | FC01/05 39 |  | Gruppe:[WindA] ALL Blinds group bis auf Wohnzimmer | K2 H rechts/lang_1 | K2 H rechts/lang_2 | K2 H rechts/lang_stop | K2 H rechts/kurz_1 | K2 H rechts/kurz_2 | K2 B rechts/lang_1 | K2 B rechts/lang_2 | K2 B rechts/lang_stop | K2 B rechts/kurz_1 | K2 B rechts/kurz_2 |
| WZ Raff S | WAGO | K19 | 1 | FC01/05 40 |  | Windalarm:[WindA] WZ Windalarm Logic | Gruppe:Raffstore Süd | Gruppe:alle bis auf Kind 1-2 Raff  | EZ 1L-U rechts/kurz_1 | EZ 1L-U rechts/kurz_2 | EZ 1L-U rechts/lang_1 | EZ 1L-U rechts/lang_2 | EZ 1L-U rechts/lang_stop | WZ 3T-U links/kurz_1 | WZ 3T-U links/kurz_2 | WZ 3T-U links/lang_stop | WZ 3T-U links/lang_1 | WZ 3T-U links/lang_2 | Gruppe:WZ/EZ/KÜ Blinds |
| WZ Raff S | WAGO | K19 | 2 | FC01/05 41 |  | Windalarm:[WindA] WZ Windalarm Logic | Gruppe:Raffstore Süd | Gruppe:alle bis auf Kind 1-2 Raff  | EZ 1L-U rechts/kurz_1 | EZ 1L-U rechts/kurz_2 | EZ 1L-U rechts/lang_1 | EZ 1L-U rechts/lang_2 | EZ 1L-U rechts/lang_stop | WZ 3T-U links/kurz_1 | WZ 3T-U links/kurz_2 | WZ 3T-U links/lang_stop | WZ 3T-U links/lang_1 | WZ 3T-U links/lang_2 | Gruppe:WZ/EZ/KÜ Blinds |
| EZ Raff SO | WAGO | K20 | 1 | FC01/05 42 |  | Gruppe:[WindA] ALL Blinds group bis auf Wohnzimmer | Gruppe:Raffstore Süd | Gruppe:alle bis auf Kind 1-2 Raff  | EZ 1L-U links/lang_1 | EZ 1L-U links/lang_2 | EZ 1L-U links/lang_stop | EZ 1L-U links/kurz_1 | EZ 1L-U links/kurz_2 | EZ 3B-L links/lang_1 | EZ 3B-L links/lang_2 | EZ 3B-L links/lang_stop | EZ 3B-L links/kurz_1 | EZ 3B-L links/kurz_2 | Gruppe:WZ/EZ/KÜ Blinds |
| EZ Raff SO | WAGO | K20 | 2 | FC01/05 43 |  | Gruppe:[WindA] ALL Blinds group bis auf Wohnzimmer | Gruppe:Raffstore Süd | Gruppe:alle bis auf Kind 1-2 Raff  | EZ 1L-U links/lang_1 | EZ 1L-U links/lang_2 | EZ 1L-U links/lang_stop | EZ 1L-U links/kurz_1 | EZ 1L-U links/kurz_2 | EZ 3B-L links/lang_1 | EZ 3B-L links/lang_2 | EZ 3B-L links/lang_stop | EZ 3B-L links/kurz_1 | EZ 3B-L links/kurz_2 | Gruppe:WZ/EZ/KÜ Blinds |
| EZ Raff SW | WAGO | K21 | 1 | FC01/05 44 |  | Gruppe:[WindA] ALL Blinds group bis auf Wohnzimmer | Gruppe:alle bis auf Kind 1-2 Raff  | EZ 1L-M rechts/lang_1 | EZ 1L-M rechts/lang_2 | EZ 1L-M rechts/lang_stop | EZ 1L-M rechts/kurz_1 | EZ 1L-M rechts/kurz_2 | EZ 3B-L rechts/lang_1 | EZ 3B-L rechts/lang_2 | EZ 3B-L rechts/lang_stop | EZ 3B-L rechts/kurz_1 | EZ 3B-L rechts/kurz_2 | Gruppe:WZ/EZ/KÜ Blinds |
| EZ Raff SW | WAGO | K21 | 2 | FC01/05 45 |  | Gruppe:[WindA] ALL Blinds group bis auf Wohnzimmer | Gruppe:alle bis auf Kind 1-2 Raff  | EZ 1L-M rechts/lang_1 | EZ 1L-M rechts/lang_2 | EZ 1L-M rechts/lang_stop | EZ 1L-M rechts/kurz_1 | EZ 1L-M rechts/kurz_2 | EZ 3B-L rechts/lang_1 | EZ 3B-L rechts/lang_2 | EZ 3B-L rechts/lang_stop | EZ 3B-L rechts/kurz_1 | EZ 3B-L rechts/kurz_2 | Gruppe:WZ/EZ/KÜ Blinds |
| EZ Raff SW Tür | WAGO | K22 | 1 | FC01/05 46 |  | Gruppe:[WindA] ALL Blinds group bis auf Wohnzimmer | Gruppe:alle bis auf Kind 1-2 Raff  | EZ 1L-M links/lang_1 | EZ 1L-M links/lang_2 | EZ 1L-M links/lang_stop | EZ 1L-M links/kurz_1 | EZ 1L-M links/kurz_2 | Gruppe:WZ/EZ/KÜ Blinds |
| EZ Raff SW Tür | WAGO | K22 | 2 | FC01/05 47 |  | Gruppe:[WindA] ALL Blinds group bis auf Wohnzimmer | Gruppe:alle bis auf Kind 1-2 Raff  | EZ 1L-M links/lang_1 | EZ 1L-M links/lang_2 | EZ 1L-M links/lang_stop | EZ 1L-M links/kurz_1 | EZ 1L-M links/kurz_2 | Gruppe:WZ/EZ/KÜ Blinds |
| KÜ Raff SW | WAGO | K23 | 1 | FC01/05 48 |  | Gruppe:[WindA] ALL Blinds group bis auf Wohnzimmer | Gruppe:alle bis auf Kind 1-2 Raff  | Kü 2F-R links/kurz_1 | Kü 2F-R links/kurz_2 | Kü 2F-R links/lang_1 | Kü 2F-R links/lang_2 | Kü 2F-R links/lang_stop | EZ 1L-O rechts/lang_1 | EZ 1L-O rechts/lang_2 | EZ 1L-O rechts/lang_stop | EZ 1L-O rechts/kurz_1 | EZ 1L-O rechts/kurz_2 | Gruppe:WZ/EZ/KÜ Blinds |
| KÜ Raff SW | WAGO | K23 | 2 | FC01/05 49 |  | Gruppe:[WindA] ALL Blinds group bis auf Wohnzimmer | Gruppe:alle bis auf Kind 1-2 Raff  | Kü 2F-R links/kurz_1 | Kü 2F-R links/kurz_2 | Kü 2F-R links/lang_1 | Kü 2F-R links/lang_2 | Kü 2F-R links/lang_stop | EZ 1L-O rechts/lang_1 | EZ 1L-O rechts/lang_2 | EZ 1L-O rechts/lang_stop | EZ 1L-O rechts/kurz_1 | EZ 1L-O rechts/kurz_2 | Gruppe:WZ/EZ/KÜ Blinds |
| KÜ Raff NW | WAGO | K24 | 1 | FC01/05 50 |  | Gruppe:[WindA] ALL Blinds group bis auf Wohnzimmer | Gruppe:alle bis auf Kind 1-2 Raff  | Kü 2F-R rechts/kurz_1 | Kü 2F-R rechts/kurz_2 | Kü 2F-R rechts/lang_stop | Kü 2F-R rechts/lang_2 | Kü 2F-R rechts/lang_1 | EZ 1L-O links/lang_1 | EZ 1L-O links/lang_2 | EZ 1L-O links/lang_stop | EZ 1L-O links/kurz_1 | EZ 1L-O links/kurz_2 | Gruppe:WZ/EZ/KÜ Blinds |
| KÜ Raff NW | WAGO | K24 | 2 | FC01/05 51 |  | Gruppe:[WindA] ALL Blinds group bis auf Wohnzimmer | Gruppe:alle bis auf Kind 1-2 Raff  | Kü 2F-R rechts/kurz_1 | Kü 2F-R rechts/kurz_2 | Kü 2F-R rechts/lang_stop | Kü 2F-R rechts/lang_2 | Kü 2F-R rechts/lang_1 | EZ 1L-O links/lang_1 | EZ 1L-O links/lang_2 | EZ 1L-O links/lang_stop | EZ 1L-O links/kurz_1 | EZ 1L-O links/kurz_2 | Gruppe:WZ/EZ/KÜ Blinds |
| PA Raff | WAGO | K59 | 1 | FC01/05 32 |  | Gruppe:[WindA] ALL Blinds group bis auf Wohnzimmer | Gruppe:alle bis auf Kind 1-2 Raff  | Zeitplan:WZ Scheduler | PA VR-U rechts/lang_1 | PA VR-U rechts/lang_2 | PA VR-U rechts/lang_stop | PA VR-U rechts/kurz_1 | PA VR-U rechts/kurz_2 | PA BA-R rechts/lang_1 | PA BA-R rechts/lang_2 | PA BA-R rechts/lang_stop | PA BA-R rechts/kurz_1 | PA BA-R rechts/kurz_2 | PA GA-U rechts/kurz_1 | PA GA-U rechts/kurz_2 | PA GA-U rechts/lang_stop | PA GA-U rechts/lang_1 | PA GA-U rechts/lang_2 |
| PA Raff | WAGO | K59 | 2 | FC01/05 33 |  | Gruppe:[WindA] ALL Blinds group bis auf Wohnzimmer | Gruppe:alle bis auf Kind 1-2 Raff  | Zeitplan:WZ Scheduler | PA VR-U rechts/lang_1 | PA VR-U rechts/lang_2 | PA VR-U rechts/lang_stop | PA VR-U rechts/kurz_1 | PA VR-U rechts/kurz_2 | PA BA-R rechts/lang_1 | PA BA-R rechts/lang_2 | PA BA-R rechts/lang_stop | PA BA-R rechts/kurz_1 | PA BA-R rechts/kurz_2 | PA GA-U rechts/kurz_1 | PA GA-U rechts/kurz_2 | PA GA-U rechts/lang_stop | PA GA-U rechts/lang_1 | PA GA-U rechts/lang_2 |

### Heizventil
| Funktion | Ausgabe | Modul | Kanal | Bus/Adresse | DMX-Device | Gesteuert von |
|---|---|---|---|---|---|---|
| SZ Heating logic | WAGO | K10 | 1 | FC01/05 0 |  |  |
| PA Heating logic | WAGO | K10 | 10 | FC01/05 9 |  |  |
| WE Heating logic | WAGO | K10 | 11 | FC01/05 10 |  |  |
| K1 Heating logic | WAGO | K10 | 2 | FC01/05 1 |  | Zeitplan:Scheduler FBH | Zeitplan:Scheduler FBH |
| K2 Heating logic | WAGO | K10 | 3 | FC01/05 2 |  | Zeitplan:Scheduler FBH | Zeitplan:Scheduler FBH |
| BÜr Heating logic | WAGO | K10 | 4 | FC01/05 3 |  |  |
| BÜg Heating logic | WAGO | K10 | 5 | FC01/05 4 |  |  |
| KÜ Heating logic | WAGO | K10 | 6 | FC01/05 5 |  | Zeitplan:Scheduler FBH | Zeitplan:Scheduler FBH |
| EZ Heating logic | WAGO | K10 | 7 | FC01/05 6 |  |  |
| WZ Heating logic | WAGO | K10 | 8 | FC01/05 7 |  |  |
| TE Heating logic | WAGO | K10 | 9 | FC01/05 8 |  | Zeitplan:Scheduler FBH | Zeitplan:Scheduler FBH |

### Temp-Sensor
| Funktion | Ausgabe | Modul | Kanal | Bus/Adresse | DMX-Device | Gesteuert von |
|---|---|---|---|---|---|---|
| SZ Temperature sensor | WAGO-AI | K12 | 1 | FC04 0 |  |  |
| K1 Temperature sensor | WAGO-AI | K12 | 2 | FC04 1 |  |  |
| K2 Temperature sensor | WAGO-AI | K12 | 3 | FC04 2 |  |  |
| BÜr Temperature sensor | WAGO-AI | K12 | 4 | FC04 3 |  |  |
| BÜg Temperature sensor | WAGO-AI | K13 | 1 | FC04 4 |  |  |
| KÜ Temperature sensor | WAGO-AI | K13 | 2 | FC04 5 |  |  |
| EZ Temperature sensor | WAGO-AI | K13 | 3 | FC04 6 |  |  |
| WZ Temperature sensor | WAGO-AI | K13 | 4 | FC04 7 |  |  |
| TE Temperature sensor | WAGO-AI | K58 | 1 | FC04 0 |  |  |
| WE Temperature sensor | WAGO-AI | K58 | 2 | FC04 1 |  |  |
| PA Temperature sensor | WAGO-AI | K58 | 3 | FC04 2 |  |  |
| GA Temperature sensor | WAGO-AI | K58 | 4 | FC04 3 |  |  |

### WP-SGReady
| Funktion | Ausgabe | Modul | Kanal | Bus/Adresse | DMX-Device | Gesteuert von |
|---|---|---|---|---|---|---|
| Wärmepumpe Anheben | WAGO | K57 | 1 | FC01/05 16 |  | Regler:Wärmepumpe Anheben Schwellwertschalter |

### Tueroeffner
| Funktion | Ausgabe | Modul | Kanal | Bus/Adresse | DMX-Device | Gesteuert von |
|---|---|---|---|---|---|---|
| Glocke | WAGO | K11 | 6 | FC01/05 21 |  |  |

### Digital
| Funktion | Ausgabe | Modul | Kanal | Bus/Adresse | DMX-Device | Gesteuert von |
|---|---|---|---|---|---|---|
| Digital actuator |  |  |  |  |  |  |

## Taster (Eingänge)
| Taster | Modul | DI-Kanäle | Modbus (FC02) | Events → Ziele |
|---|---|---|---|---|
| SZ L1 links | K1 | 1,2 | 0,1 | lang_1: Tutondo UDP | lang_2: Tutondo UDP | kurz_2: Tutondo UDP | kurz_1: Tutondo UDP |
| SZ L1 rechts | K1 | 3,4 | 2,3 | kurz_2: SZ Raff SO | kurz_1: SZ Raff SO | lang_1: SZ Raff SO | lang_2: SZ Raff SO | lang_stop: SZ Raff SO |
| SZ L2 links | K1 | 5,6 | 4,5 | kurz_2: SZ Licht Bett links | kurz_1: SZ Licht Bett links | lang_2: ALL/Home Dimlight group |
| SZ L2 rechts | K1 | 7,8 | 6,7 | lang_1: SZ Dimlight group LED Bett, LED Komode, Licht Decke | lang_2: SZ Dimlight group LED Bett, LED Komode, Licht Decke | lang_stop: SZ Dimlight group LED Bett, LED Komode, Licht Decke | kurz_2: SZ Impulsesequence, SZ Licht 2, SZ Licht 1 | kurz_1: SZ Impulsesequence |
| SZ R1 links | K1 | 9,10 | 8,9 | lang_1: SZ Dimlight group LED Bett, LED Komode, Licht Decke | lang_2: SZ Dimlight group LED Bett, LED Komode, Licht Decke | lang_stop: SZ Dimlight group LED Bett, LED Komode, Licht Decke | kurz_1: SZ Impulsesequence | kurz_2: SZ Impulsesequence, SZ Licht 1, SZ Licht 2 |
| SZ R1 rechts | K1 | 11,12 | 10,11 | kurz_1: SZ Licht Bett rechts | kurz_2: SZ Licht Bett rechts | lang_2: ALL/Home Dimlight group |
| SZ R2 links | K1 | 13,14 | 12,13 | kurz_1: SZ Raff SO | kurz_2: SZ Raff SO | lang_1: SZ Raff SO | lang_2: SZ Raff SO | lang_stop: SZ Raff SO |
| SZ R2 rechts | K1 | 15,16 | 14,15 | lang_1: Tutondo UDP | lang_2: Tutondo UDP | kurz_2: Tutondo UDP | kurz_1: Tutondo UDP |
| K1-B links | K2 | 11,12 | 26,27 | lang_1: K1 Licht Decke | lang_2: K1 Licht Decke | lang_stop: K1 Licht Decke | kurz_1: K1 Impulsesequence | kurz_2: K1 Impulsesequence, K1 Licht Decke |
| K1-B rechts | K2 | 13,14 | 28,29 | kurz_1: K1 Raff SO, K1 Raff SW | kurz_2: K1 Raff SO, K1 Raff SW | lang_1: K1 Raff SO, K1 Raff SW | lang_2: K1 Raff SO, K1 Raff SW | lang_stop: K1 Raff SO, K1 Raff SW |
| K1-H links | K2 | 7,8 | 22,23 | lang_1: K1 Licht Decke | lang_2: K1 Licht Decke | lang_stop: K1 Licht Decke | kurz_1: K1 Impulsesequence | kurz_2: K1 Impulsesequence, K1 Licht Decke |
| K1-H rechts | K2 | 9,10 | 24,25 | kurz_1: K1 Raff SO, K1 Raff SW | kurz_2: K1 Raff SO, K1 Raff SW | lang_1: K1 Raff SO, K1 Raff SW | lang_2: K1 Raff SO, K1 Raff SW | lang_stop: K1 Raff SO, K1 Raff SW |
| K2 H links | K2 | 15,16 | 30,31 | lang_1: K2 Dimlight | lang_2: K2 Dimlight | lang_stop: K2 Dimlight | kurz_2: K2 Dimlight, K2 Impulsesequence | kurz_1: K2 Impulsesequence |
| SZ H1 links | K2 | 1,2 | 16,17 | lang_1: SZ Dimlight group LED Bett, LED Komode, Licht Decke | lang_2: SZ Dimlight group LED Bett, LED Komode, Licht Decke | lang_stop: SZ Dimlight group LED Bett, LED Komode, Licht Decke | kurz_1: SZ Impulsesequence | kurz_2: SZ Impulsesequence, SZ Licht 1, SZ Licht 2 |
| SZ H2 links | K2 | 3,4 | 18,19 | lang_1: Tutondo UDP | lang_2: Tutondo UDP | kurz_2: Tutondo UDP | kurz_1: Tutondo UDP |
| SZ H2 rechts | K2 | 5,6 | 20,21 | kurz_1: SZ Raff SO | kurz_2: SZ Raff SO | lang_1: SZ Raff SO | lang_2: SZ Raff SO | lang_stop: SZ Raff SO |
| Ba H links | K3 | 7,8 | 38,39 | lang_stop: BA Dimlight group Licht Decke, LED Stripes Bade/Dusche | lang_2: BA Dimlight group Licht Decke, LED Stripes Bade/Dusche | lang_1: BA Dimlight group Licht Decke, LED Stripes Bade/Dusche | kurz_1: BA Impulsesequence | kurz_2: BA Licht 2, BA Licht 1, BA Impulsesequence, Tutondo UDP |
| Ba H rechts | K3 | 9,10 | 40,41 | lang_1: Tutondo UDP | lang_2: Tutondo UDP | kurz_2: Tutondo UDP | kurz_1: Tutondo UDP |
| Ba S links | K3 | 11,12 | 42,43 | PRESSED1: BA Licht Spiegel links | PRESSED2: BA Licht Spiegel links |
| Ba S rechts | K3 | 13,14 | 44,45 | PRESSED1: BA Licht Spiegel rechts | PRESSED2: BA Licht Spiegel rechts |
| BÜr 1 links | K3 | 15,16 | 46,47 | PRESSED1: BÜr Dimlight | PRESSED2: BÜr Dimlight |
| K2 B links | K3 | 3,4 | 34,35 | kurz_2: K2 Dimlight, K2 Impulsesequence | lang_1: K2 Dimlight | lang_2: K2 Dimlight | lang_stop: K2 Dimlight | kurz_1: K2 Impulsesequence |
| K2 B rechts | K3 | 5,6 | 36,37 | lang_1: K2 Raff S | lang_2: K2 Raff S | lang_stop: K2 Raff S | kurz_1: K2 Raff S | kurz_2: K2 Raff S |
| K2 H rechts | K3 | 1,2 | 32,33 | lang_1: K2 Raff S | lang_2: K2 Raff S | lang_stop: K2 Raff S | kurz_1: K2 Raff S | kurz_2: K2 Raff S |
| BÜg 1 links | K4 | 3,4 | 50,51 | PRESSED1: BÜg Dimlight | PRESSED2: BÜg Dimlight |
| BÜg 1 rechts | K4 | 5,6 | 52,53 | lang_1: Tutondo UDP | lang_2: Tutondo UDP | kurz_2: Tutondo UDP | kurz_1: Tutondo UDP |
| BÜr 1 rechts | K4 | 1,2 | 48,49 | lang_1: Tutondo UDP | lang_2: Tutondo UDP | kurz_2: Tutondo UDP | kurz_1: Tutondo UDP |
| Kü 1S links | K4 | 7,8 | 54,55 | kurz_1: KÜ Dimlight group | kurz_2: KÜ Dimlight group |
| Kü 1S rechts | K4 | 9,10 | 56,57 | lang_1: Tutondo UDP | lang_2: Tutondo UDP | kurz_2: Tutondo UDP | kurz_1: Tutondo UDP |
| Kü 2F-L links | K4 | 11,12 | 58,59 | PRESSED1: KÜ Spot Decke | PRESSED2: KÜ Spot Decke |
| Kü 2F-L rechts | K4 | 13,14 | 60,61 | lang_1: Tutondo UDP | lang_2: Tutondo UDP | kurz_2: Tutondo UDP | kurz_1: Tutondo UDP |
| Kü 2F-R links | K4 | 15,16 | 62,63 | kurz_1: KÜ Raff SW | kurz_2: KÜ Raff SW | lang_1: KÜ Raff SW | lang_2: KÜ Raff SW | lang_stop: KÜ Raff SW |
| EZ 1L-M links | K5 | 11,12 | 74,75 | lang_1: EZ Raff SW Tür | lang_2: EZ Raff SW Tür | lang_stop: EZ Raff SW Tür | kurz_1: EZ Raff SW Tür | kurz_2: EZ Raff SW Tür |
| EZ 1L-M rechts | K5 | 13,14 | 76,77 | lang_1: EZ Raff SW | lang_2: EZ Raff SW | lang_stop: EZ Raff SW | kurz_1: EZ Raff SW | kurz_2: EZ Raff SW |
| EZ 1L-O links | K5 | 7,8 | 70,71 | lang_1: KÜ Raff NW | lang_2: KÜ Raff NW | lang_stop: KÜ Raff NW | kurz_1: KÜ Raff NW | kurz_2: KÜ Raff NW |
| EZ 1L-O rechts | K5 | 9,10 | 72,73 | lang_1: KÜ Raff SW | lang_2: KÜ Raff SW | lang_stop: KÜ Raff SW | kurz_1: KÜ Raff SW | kurz_2: KÜ Raff SW |
| EZ 1L-U links | K5 | 15,16 | 78,79 | lang_1: EZ Raff SO | lang_2: EZ Raff SO | lang_stop: EZ Raff SO | kurz_1: EZ Raff SO | kurz_2: EZ Raff SO |
| Kü 2F-R rechts | K5 | 1,2 | 64,65 | kurz_1: KÜ Raff NW | kurz_2: KÜ Raff NW | lang_stop: KÜ Raff NW | lang_2: KÜ Raff NW | lang_1: KÜ Raff NW |
| Kü 3I links | K5 | 3,4 | 66,67 | kurz_1: KÜ Dimlight group | kurz_2: KÜ Dimlight group |
| Kü 3I rechts | K5 | 5,6 | 68,69 | lang_1: Tutondo UDP | lang_2: Tutondo UDP | kurz_2: Tutondo UDP | kurz_1: Tutondo UDP |
| GA Hi-O links | K50 | 9,10 | 8,9 | PRESSED2: Ga Hauptlicht, GA Sequenz Hauptlicht | lang_1: Ga Hauptlicht | kurz_1: GA Sequenz Hauptlicht |
| GA Hi-O rechts | K50 | 11,12 | 10,11 | PRESSED2: GA Gehlicht, GA Sequenz Gehlicht | kurz_1: GA Sequenz Gehlicht | lang_1: GA Gehlicht |
| GA Hi-U links | K50 | 13,14 | 12,13 | PRESSED2: Ost Sequenz, [A] Ost Dimlight | kurz_1: Ost Sequenz |
| GA Hi-U rechts | K50 | 15,16 | 14,15 | lang_1: Tutondo UDP | lang_2: Tutondo UDP | kurz_2: Tutondo UDP | kurz_1: Tutondo UDP |
| GA Vo-O links | K50 | 1,2 | 0,1 | lang_1: Ga Hauptlicht | kurz_1: GA Sequenz Hauptlicht | kurz_2: Ga Hauptlicht, GA Sequenz Hauptlicht | lang_2: Virtueller Schalter Alles aus |
| GA Vo-O rechts | K50 | 3,4 | 2,3 | PRESSED2: GA Gehlicht, GA Sequenz Gehlicht | kurz_1: GA Sequenz Gehlicht | lang_1: GA Gehlicht |
| GA Vo-U links | K50 | 5,6 | 4,5 | kurz_1: [A] Tor Sequenz Taster | kurz_2: [A] Tor Dimlight, [A] Tor Sequenz Taster, [A] Tor Sequenz Bewegung |
| GA Vo-U rechts | K50 | 7,8 | 6,7 | lang_2: Tutondo UDP | lang_1: Tutondo UDP | kurz_2: Tutondo UDP | kurz_1: Tutondo UDP |
| GA PA-O links | K51 | 1,2 | 16,17 | PRESSED2: Ga Hauptlicht, GA Sequenz Hauptlicht | lang_1: Ga Hauptlicht | kurz_1: GA Sequenz Hauptlicht |
| GA PA-O rechts | K51 | 3,4 | 18,19 | PRESSED2: GA Gehlicht, GA Sequenz Gehlicht | kurz_1: GA Sequenz Gehlicht | lang_1: GA Gehlicht |
| GA PA-U links | K51 | 5,6 | 20,21 |  |
| GA PA-U rechts | K51 | 7,8 | 22,23 | lang_2: Tutondo UDP | lang_1: Tutondo UDP | kurz_2: Tutondo UDP | kurz_1: Tutondo UDP |
| PA VR-O links | K51 | 13,14 | 28,29 | PRESSED2: PA Light Decke, Sequence | lang_1: PA Light Decke | kurz_1: Sequence |
| PA VR-U links | K51 | 15,16 | 30,31 | lang_1: Tutondo UDP | lang_2: Tutondo UDP | kurz_2: Tutondo UDP | kurz_1: Tutondo UDP |
| WE 1 links | K51 | 9,10 | 24,25 | PRESSED1: WE Licht Decke | PRESSED2: WE Licht Decke |
| WE 1 rechts | K51 | 11,12 | 26,27 | lang_1: Tutondo UDP | lang_2: Tutondo UDP | kurz_2: Tutondo UDP | kurz_1: Tutondo UDP |
| PA BA-L links | K52 | 3,4 | 34,35 | PRESSED2: PA Light Decke, Sequence | lang_1: PA Light Decke | kurz_1: Sequence |
| PA BA-R links | K52 | 5,6 | 36,37 | lang_1: Tutondo UDP | lang_2: Tutondo UDP | kurz_2: Tutondo UDP | kurz_1: Tutondo UDP |
| PA BA-R rechts | K52 | 7,8 | 38,39 | lang_1: PA Raff | lang_2: PA Raff | lang_stop: PA Raff | kurz_1: PA Raff | kurz_2: PA Raff |
| PA GA-O links | K52 | 9,10 | 40,41 | lang_1: PA Light Decke | kurz_1: Sequence | lang_2: Virtueller Schalter Alles aus | kurz_2: PA Light Decke, Sequence |
| PA GA-U links | K52 | 11,12 | 42,43 | lang_1: Tutondo UDP | lang_2: Tutondo UDP | kurz_2: Tutondo UDP | kurz_1: Tutondo UDP |
| PA GA-U rechts | K52 | 13,14 | 44,45 | kurz_1: PA Raff | kurz_2: PA Raff | lang_stop: PA Raff | lang_1: PA Raff | lang_2: PA Raff |
| PA VR-U rechts | K52 | 1,2 | 32,33 | lang_1: PA Raff | lang_2: PA Raff | lang_stop: PA Raff | kurz_1: PA Raff | kurz_2: PA Raff |
| TE 1 links | K52 | 15,16 | 46,47 | PRESSED1: TE Licht Decke | PRESSED2: TE Licht Decke |
| VR TÜ links | K53 | 1,2 | 48,49 | PRESSED2: ALL/Home Dimlight group, Tutondo UDP, Tutondo UDP, Tutondo UDP, Tutondo UDP, Tutondo UDP, Tutondo UDP, Tutondo UDP, Tutondo UDP, Tutondo UDP |
| EZ 1L-U rechts | K6 | 1,2 | 80,81 | kurz_1: WZ Raff S | kurz_2: WZ Raff S | lang_1: WZ Raff S | lang_2: WZ Raff S | lang_stop: WZ Raff S |
| EZ 2T links | K6 | 3,4 | 82,83 | kurz_1: WZ Impulsesequence | kurz_2: WZ Impulsesequence, WZ/EZ Dimlight group Licht Decke WZ/EZ, Stripes KÜ, WZ Impulsesequence, WZ Licht Lesen, WZ Licht TV |
| EZ 2T rechts | K6 | 5,6 | 84,85 | kurz_1: [A] Esszimmer Sequenz Taster | kurz_2: [A] Esszimmer Dimlight, [A] Esszimmer Sequenz Taster, [A] Esszimmer Sequenz Bewegung |
| EZ 3B-L links | K6 | 11,12 | 90,91 | lang_1: EZ Raff SO | lang_2: EZ Raff SO | lang_stop: EZ Raff SO | kurz_1: EZ Raff SO | kurz_2: EZ Raff SO |
| EZ 3B-L rechts | K6 | 13,14 | 92,93 | lang_1: EZ Raff SW | lang_2: EZ Raff SW | lang_stop: EZ Raff SW | kurz_1: EZ Raff SW | kurz_2: EZ Raff SW |
| EZ 3B-R links | K6 | 7,8 | 86,87 | kurz_1: WZ Impulsesequence | kurz_2: WZ Impulsesequence, WZ/EZ Dimlight group Licht Decke WZ/EZ, Stripes KÜ, WZ Impulsesequence, WZ Licht Lesen, WZ Licht TV |
| EZ 3B-R rechts | K6 | 9,10 | 88,89 | lang_1: Tutondo UDP | lang_2: Tutondo UDP | kurz_2: Tutondo UDP | kurz_1: Tutondo UDP |
| WZ 1Bür links | K6 | 15,16 | 94,95 | kurz_1: WZ/EZ Licht 1 | kurz_2: WZ/EZ Licht 1, WZ Impulsesequence, WZ Licht Lesen, WZ Licht TV, WZ Impulsesequence |
| TE 1 links | K7 | 15,16 | 110,111 | kurz_2: [A] Terrasse L.M.R. Dimlight group, [A] Terrasse Sequenz Taster, [A] Terrasse M Dimlight | kurz_1: [A] Terrasse Sequenz Taster | lang_1: [A] Terrasse L.M.R. Dimlight group |
| WZ 2Büg links | K7 | 1,2 | 96,97 | kurz_1: WZ/EZ Licht 1 | kurz_2: WZ/EZ Licht 1, WZ Impulsesequence, WZ Licht Lesen, WZ Licht TV, WZ Impulsesequence |
| WZ 3T-O links | K7 | 3,4 | 98,99 | kurz_1: WZ/EZ Licht 1 | kurz_2: WZ/EZ Licht 1, WZ Impulsesequence, WZ Licht Lesen, WZ Licht TV, WZ Impulsesequence |
| WZ 3T-O rechts | K7 | 5,6 | 100,101 | kurz_1: [A] Terrasse Sequenz Taster | kurz_2: [A] Terrasse Sequenz Taster, [A] Terrasse M Dimlight, [A] Terrasse L.M.R. Dimlight group | lang_1: [A] Terrasse L.M.R. Dimlight group |
| WZ 3T-U links | K7 | 7,8 | 102,103 | kurz_1: WZ Raff S | kurz_2: WZ Raff S | lang_stop: WZ Raff S | lang_1: WZ Raff S | lang_2: WZ Raff S |
| WZ 3T-U rechts | K7 | 9,10 | 104,105 | kurz_1: Tutondo UDP | kurz_2: Tutondo UDP | lang_1: Tutondo UDP | lang_2: Tutondo UDP |
| WZ 4C links | K7 | 11,12 | 106,107 | kurz_1: WZ/EZ/KÜ Blinds | kurz_2: WZ/EZ/KÜ Blinds |
| WZ 5K links | K7 | 13,14 | 108,109 | kurz_2: WZ/EZ/KÜ ALL Dimlight group, Tutondo UDP |
| EZ 1R-M links | K8 | 11,12 | 122,123 | kurz_1: EZ Licht Decke | kurz_2: EZ Licht Decke | lang_stop: EZ Licht Decke | lang_2: EZ Licht Decke | lang_1: EZ Licht Decke |
| EZ 1R-M rechts | K8 | 13,14 | 124,125 | kurz_1: EZ LED Stripes Decke | kurz_2: EZ LED Stripes Decke | lang_1: EZ LED Stripes Decke | lang_2: EZ LED Stripes Decke | lang_stop: EZ LED Stripes Decke |
| EZ 1R-O links | K8 | 7,8 | 118,119 | kurz_1: KÜ Licht Decke | kurz_2: KÜ Licht Decke |
| EZ 1R-O rechts | K8 | 9,10 | 120,121 | kurz_1: KÜ LED Stripes Decke | kurz_2: KÜ LED Stripes Decke | lang_stop: KÜ LED Stripes Decke | lang_2: KÜ LED Stripes Decke | lang_1: KÜ LED Stripes Decke |
| EZ 1R-U links | K8 | 15,16 | 126,127 | kurz_1: WZ Decke | kurz_2: WZ Decke |
| TE 1 rechts | K8 | 1,2 | 112,113 | lang_1: Tutondo UDP | lang_2: Tutondo UDP | kurz_2: Tutondo UDP | kurz_1: Tutondo UDP |
| WZ 4C rechts | K8 | 5,6 | 116,117 | kurz_2: WZ Impulsesequence, WZ Impulsesequence, WZ Licht Lesen, WZ Licht TV | kurz_1: WZ Impulsesequence, WZ Impulsesequence |
| EZ 1R-U rechts | K9 | 1,2 | 128,129 | lang_stop: WZ Dimlight group Indirekt Fernsehen | lang_2: WZ Dimlight group Indirekt Fernsehen | lang_1: WZ Dimlight group Indirekt Fernsehen | kurz_1: WZ Dimlight group Indirekt Fernsehen | kurz_2: WZ Dimlight group Indirekt Fernsehen |
| WZ 5K rechts | K9 | 3,4 | 130,131 | lang_stop: WZ/EZ/KÜ Blinds | lang_2: WZ/EZ/KÜ Blinds | lang_1: WZ/EZ/KÜ Blinds | kurz_1: WZ/EZ/KÜ Blinds | kurz_2: WZ/EZ/KÜ Blinds |