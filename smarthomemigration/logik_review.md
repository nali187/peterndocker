# Logik- & Werte-Review – Automation Next Rekonstruktion

**90 Taster**, 9 Szenen, 11 Heizkreise, 12 Raffstore, 4 Zeitplan-Knoten, 2 Windalarm, 4 Heizstabregler (PV-Überschuss), Umwelt-Automatik & Audio.

> Jede Zeile gegen reale Anlage prüfen, in ✓ abhaken, Abweichung in „Korrektur". Werte sind **Startwerte aus dem Export** – Fahrzeiten/Sollwerte beim Inbetriebnehmen nachmessen.

## Taster

> **Langdruck-Schwelle** ist jetzt zentral in `logic.yaml` → `config.langdruck_schwelle_ms: 300` (gilt für alle Taster, eine Stelle zum Nachbessern).

### Bad [BA]
| Taster | Event | Aktion | ✓ | Korrektur |
|---|---|---|---|---|
| Ba H links | kurz_1 | sequenz → BA Impulsesequence [Szene BA Licht 1 / Szene BA Licht 2] |  |  |
|  | kurz_2 | szene → BA Licht 2; szene → BA Licht 1; sequenz → BA Impulsesequence [Szene BA Licht 1 / Szene BA Licht 2]; audio → Zone 4 off |  |  |
|  | lang_1 | licht_heller → BA Dimlight group Licht Decke, LED Stripes Bade/Dusche |  |  |
|  | lang_2 | licht_dunkler → BA Dimlight group Licht Decke, LED Stripes Bade/Dusche |  |  |
|  | lang_stop | licht_dim_stop → BA Dimlight group Licht Decke, LED Stripes Bade/Dusche |  |  |
| Ba H rechts | kurz_1 | audio → Zone 4 Source + |  |  |
|  | kurz_2 | audio → Zone 4 off |  |  |
|  | lang_1 | audio → Zone 4 Volume + |  |  |
|  | lang_2 | audio → Zone 4 Voume - |  |  |
| Ba S links | druck_1 | licht_ein → BA Licht Spiegel links |  |  |
|  | druck_2 | licht_aus → BA Licht Spiegel links |  |  |
| Ba S rechts | druck_1 | licht_ein → BA Licht Spiegel rechts |  |  |
|  | druck_2 | licht_aus → BA Licht Spiegel rechts |  |  |

### Bügelraum [BÜg]
| Taster | Event | Aktion | ✓ | Korrektur |
|---|---|---|---|---|
| BÜg 1 links | druck_1 | licht_ein → BÜg Dimlight |  |  |
|  | druck_2 | licht_aus → BÜg Dimlight |  |  |
| BÜg 1 rechts | kurz_1 | audio → Zone 2 Source + |  |  |
|  | kurz_2 | audio → Zone 2 off |  |  |
|  | lang_1 | audio → Zone 2 Volume +  |  |  |
|  | lang_2 | audio → Zone 2 Volume - |  |  |

### Büro [BÜr]
| Taster | Event | Aktion | ✓ | Korrektur |
|---|---|---|---|---|
| BÜr 1 links | druck_1 | licht_ein → BÜr Dimlight |  |  |
|  | druck_2 | licht_aus → BÜr Dimlight |  |  |
| BÜr 1 rechts | kurz_1 | audio → Zone 3 Source + |  |  |
|  | kurz_2 | audio → Zone 3 off |  |  |
|  | lang_1 | audio → Zone 3 Volume + |  |  |
|  | lang_2 | audio → Zone 3 Volume - |  |  |

### Esszimmer [EZ]
| Taster | Event | Aktion | ✓ | Korrektur |
|---|---|---|---|---|
| EZ 1L-M links | kurz_1 | raffstore_auf → EZ Raff SW Tür |  |  |
|  | kurz_2 | raffstore_ab → EZ Raff SW Tür |  |  |
|  | lang_1 | raffstore_lamelle_auf → EZ Raff SW Tür |  |  |
|  | lang_2 | raffstore_lamelle_ab → EZ Raff SW Tür |  |  |
|  | lang_stop | raffstore_stop → EZ Raff SW Tür |  |  |
| EZ 1L-M rechts | kurz_1 | raffstore_auf → EZ Raff SW |  |  |
|  | kurz_2 | raffstore_ab → EZ Raff SW |  |  |
|  | lang_1 | raffstore_lamelle_auf → EZ Raff SW |  |  |
|  | lang_2 | raffstore_lamelle_ab → EZ Raff SW |  |  |
|  | lang_stop | raffstore_stop → EZ Raff SW |  |  |
| EZ 1L-O links | kurz_1 | raffstore_auf → KÜ Raff NW |  |  |
|  | kurz_2 | raffstore_ab → KÜ Raff NW |  |  |
|  | lang_1 | raffstore_lamelle_auf → KÜ Raff NW |  |  |
|  | lang_2 | raffstore_lamelle_ab → KÜ Raff NW |  |  |
|  | lang_stop | raffstore_stop → KÜ Raff NW |  |  |
| EZ 1L-O rechts | kurz_1 | raffstore_auf → KÜ Raff SW |  |  |
|  | kurz_2 | raffstore_ab → KÜ Raff SW |  |  |
|  | lang_1 | raffstore_lamelle_auf → KÜ Raff SW |  |  |
|  | lang_2 | raffstore_lamelle_ab → KÜ Raff SW |  |  |
|  | lang_stop | raffstore_stop → KÜ Raff SW |  |  |
| EZ 1L-U links | kurz_1 | raffstore_auf → EZ Raff SO |  |  |
|  | kurz_2 | raffstore_ab → EZ Raff SO |  |  |
|  | lang_1 | raffstore_lamelle_auf → EZ Raff SO |  |  |
|  | lang_2 | raffstore_lamelle_ab → EZ Raff SO |  |  |
|  | lang_stop | raffstore_stop → EZ Raff SO |  |  |
| EZ 1L-U rechts | kurz_1 | raffstore_auf → WZ Raff S |  |  |
|  | kurz_2 | raffstore_ab → WZ Raff S |  |  |
|  | lang_1 | raffstore_lamelle_auf → WZ Raff S |  |  |
|  | lang_2 | raffstore_lamelle_ab → WZ Raff S |  |  |
|  | lang_stop | raffstore_stop → WZ Raff S |  |  |
| EZ 1R-M links | kurz_1 | licht_szene_ein → EZ Licht Decke |  |  |
|  | kurz_2 | licht_aus → EZ Licht Decke |  |  |
|  | lang_1 | licht_heller → EZ Licht Decke |  |  |
|  | lang_2 | licht_dunkler → EZ Licht Decke |  |  |
|  | lang_stop | licht_dim_stop → EZ Licht Decke |  |  |
| EZ 1R-M rechts | kurz_1 | licht_szene_ein → EZ LED Stripes Decke |  |  |
|  | kurz_2 | licht_aus → EZ LED Stripes Decke |  |  |
|  | lang_1 | licht_heller → EZ LED Stripes Decke |  |  |
|  | lang_2 | licht_dunkler → EZ LED Stripes Decke |  |  |
|  | lang_stop | licht_dim_stop → EZ LED Stripes Decke |  |  |
| EZ 1R-O links | kurz_1 | licht_ein → KÜ Licht Decke |  |  |
|  | kurz_2 | licht_aus → KÜ Licht Decke |  |  |
| EZ 1R-O rechts | kurz_1 | licht_szene_ein → KÜ LED Stripes Decke |  |  |
|  | kurz_2 | licht_aus → KÜ LED Stripes Decke |  |  |
|  | lang_1 | licht_heller → KÜ LED Stripes Decke |  |  |
|  | lang_2 | licht_dunkler → KÜ LED Stripes Decke |  |  |
|  | lang_stop | licht_dim_stop → KÜ LED Stripes Decke |  |  |
| EZ 1R-U links | kurz_1 | licht_ein → WZ Decke |  |  |
|  | kurz_2 | licht_aus → WZ Decke |  |  |
| EZ 1R-U rechts | kurz_1 | licht_szene_ein → WZ Dimlight group Indirekt Fernsehen |  |  |
|  | kurz_2 | licht_aus → WZ Dimlight group Indirekt Fernsehen |  |  |
|  | lang_1 | licht_heller → WZ Dimlight group Indirekt Fernsehen |  |  |
|  | lang_2 | licht_dunkler → WZ Dimlight group Indirekt Fernsehen |  |  |
|  | lang_stop | licht_dim_stop → WZ Dimlight group Indirekt Fernsehen |  |  |
| EZ 2T links | kurz_1 | sequenz → WZ Impulsesequence [Szene WZ/EZ Licht 1 / Szene EZ Licht 2] |  |  |
|  | kurz_2 | sequenz → WZ Impulsesequence [Szene WZ/EZ Licht 1 / Szene EZ Licht 2]; licht_aus → WZ/EZ Dimlight group Licht Decke WZ/EZ, Stripes KÜ; sequenz → WZ Impulsesequence [Szene WZ/EZ Licht 1 / Szene EZ Licht 2]; szene → WZ Licht Lesen; szene → WZ Licht TV |  |  |
| EZ 2T rechts | kurz_1 | sequenz → [A] Esszimmer Sequenz Taster [[A] Esszimmer Dimlight ein / [A] Esszimmer Dimlight aus nach 180s] |  |  |
|  | kurz_2 | licht_aus → [A] Esszimmer Dimlight; sequenz → [A] Esszimmer Sequenz Taster [[A] Esszimmer Dimlight ein / [A] Esszimmer Dimlight aus nach 180s]; sequenz → [A] Esszimmer Sequenz Bewegung [[A] Esszimmer Dimlight ein / [A] Esszimmer Dimlight aus nach 180s] |  |  |
| EZ 3B-L links | kurz_1 | raffstore_auf → EZ Raff SO |  |  |
|  | kurz_2 | raffstore_ab → EZ Raff SO |  |  |
|  | lang_1 | raffstore_lamelle_auf → EZ Raff SO |  |  |
|  | lang_2 | raffstore_lamelle_ab → EZ Raff SO |  |  |
|  | lang_stop | raffstore_stop → EZ Raff SO |  |  |
| EZ 3B-L rechts | kurz_1 | raffstore_auf → EZ Raff SW |  |  |
|  | kurz_2 | raffstore_ab → EZ Raff SW |  |  |
|  | lang_1 | raffstore_lamelle_auf → EZ Raff SW |  |  |
|  | lang_2 | raffstore_lamelle_ab → EZ Raff SW |  |  |
|  | lang_stop | raffstore_stop → EZ Raff SW |  |  |
| EZ 3B-R links | kurz_1 | sequenz → WZ Impulsesequence [Szene WZ/EZ Licht 1 / Szene EZ Licht 2] |  |  |
|  | kurz_2 | sequenz → WZ Impulsesequence [Szene WZ/EZ Licht 1 / Szene EZ Licht 2]; licht_aus → WZ/EZ Dimlight group Licht Decke WZ/EZ, Stripes KÜ; sequenz → WZ Impulsesequence [Szene WZ/EZ Licht 1 / Szene EZ Licht 2]; szene → WZ Licht Lesen; szene → WZ Licht TV |  |  |
| EZ 3B-R rechts | kurz_1 | audio → Zone 1 Source + |  |  |
|  | kurz_2 | audio → Zone 1 off |  |  |
|  | lang_1 | audio → Zone 1 Volume + |  |  |
|  | lang_2 | audio → Zone 1 Volume - |  |  |

### Garage [GA]
| Taster | Event | Aktion | ✓ | Korrektur |
|---|---|---|---|---|
| GA Hi-O links | kurz_1 | sequenz → GA Sequenz Hauptlicht [Ga Hauptlicht ein / Ga Hauptlicht aus nach 600s] |  |  |
|  | lang_1 | licht_ein → Ga Hauptlicht |  |  |
|  | druck_2 | licht_aus → Ga Hauptlicht; sequenz → GA Sequenz Hauptlicht [Ga Hauptlicht ein / Ga Hauptlicht aus nach 600s] |  |  |
| GA Hi-O rechts | kurz_1 | sequenz → GA Sequenz Gehlicht [GA Gehlicht ein / GA Gehlicht aus nach 600s] |  |  |
|  | lang_1 | licht_ein → GA Gehlicht |  |  |
|  | druck_2 | licht_aus → GA Gehlicht; sequenz → GA Sequenz Gehlicht [GA Gehlicht ein / GA Gehlicht aus nach 600s] |  |  |
| GA Hi-U links | kurz_1 | sequenz → Ost Sequenz [[A] Ost Dimlight ein / [A] Ost Dimlight aus nach 600s] |  |  |
|  | druck_2 | sequenz → Ost Sequenz [[A] Ost Dimlight ein / [A] Ost Dimlight aus nach 600s]; licht_aus → [A] Ost Dimlight |  |  |
| GA Hi-U rechts | kurz_1 | audio → Zone 8 Source + |  |  |
|  | kurz_2 | audio → Zone 8 off |  |  |
|  | lang_1 | audio → Zone 8 Volume + |  |  |
|  | lang_2 | audio → Zone 8 Volume - |  |  |
| GA PA-O links | kurz_1 | sequenz → GA Sequenz Hauptlicht [Ga Hauptlicht ein / Ga Hauptlicht aus nach 600s] |  |  |
|  | lang_1 | licht_ein → Ga Hauptlicht |  |  |
|  | druck_2 | licht_aus → Ga Hauptlicht; sequenz → GA Sequenz Hauptlicht [Ga Hauptlicht ein / Ga Hauptlicht aus nach 600s] |  |  |
| GA PA-O rechts | kurz_1 | sequenz → GA Sequenz Gehlicht [GA Gehlicht ein / GA Gehlicht aus nach 600s] |  |  |
|  | lang_1 | licht_ein → GA Gehlicht |  |  |
|  | druck_2 | licht_aus → GA Gehlicht; sequenz → GA Sequenz Gehlicht [GA Gehlicht ein / GA Gehlicht aus nach 600s] |  |  |
| GA PA-U rechts | kurz_1 | audio → Zone 8 Source + |  |  |
|  | kurz_2 | audio → Zone 8 off |  |  |
|  | lang_1 | audio → Zone 8 Volume + |  |  |
|  | lang_2 | audio → Zone 8 Volume - |  |  |
| GA Vo-O links | kurz_1 | sequenz → GA Sequenz Hauptlicht [Ga Hauptlicht ein / Ga Hauptlicht aus nach 600s] |  |  |
|  | kurz_2 | licht_aus → Ga Hauptlicht; sequenz → GA Sequenz Hauptlicht [Ga Hauptlicht ein / Ga Hauptlicht aus nach 600s] |  |  |
|  | lang_1 | licht_ein → Ga Hauptlicht |  |  |
|  | lang_2 | intern → Virtueller Schalter Alles aus |  |  |
| GA Vo-O rechts | kurz_1 | sequenz → GA Sequenz Gehlicht [GA Gehlicht ein / GA Gehlicht aus nach 600s] |  |  |
|  | lang_1 | licht_ein → GA Gehlicht |  |  |
|  | druck_2 | licht_aus → GA Gehlicht; sequenz → GA Sequenz Gehlicht [GA Gehlicht ein / GA Gehlicht aus nach 600s] |  |  |
| GA Vo-U links | kurz_1 | sequenz → [A] Tor Sequenz Taster [[A] Tor Dimlight ein / [A] Tor Dimlight aus nach 600s] |  |  |
|  | kurz_2 | licht_aus → [A] Tor Dimlight; sequenz → [A] Tor Sequenz Taster [[A] Tor Dimlight ein / [A] Tor Dimlight aus nach 600s]; sequenz → [A] Tor Sequenz Bewegung [[A] Tor Dimlight ein / [A] Tor Dimlight aus nach 180s] |  |  |
| GA Vo-U rechts | kurz_1 | audio → Zone 8 Source + |  |  |
|  | kurz_2 | audio → Zone 8 off |  |  |
|  | lang_1 | audio → Zone 8 Volume + |  |  |
|  | lang_2 | audio → Zone 8 Volume - |  |  |

### Kinderzimmer 1 [K1]
| Taster | Event | Aktion | ✓ | Korrektur |
|---|---|---|---|---|
| K1-B links | kurz_1 | sequenz → K1 Impulsesequence [K1 Licht Decke dimm-schritt] | ✓ | 2026-12-27 (Paul): schaltet immer 100 %, Stufen entfallen vorerst. |
|  | kurz_2 | sequenz → K1 Impulsesequence [K1 Licht Decke dimm-schritt]; licht_aus → K1 Licht Decke |  |  |
|  | lang_1 | licht_heller → K1 Licht Decke |  |  |
|  | lang_2 | licht_dunkler → K1 Licht Decke |  |  |
|  | lang_stop | licht_dim_stop → K1 Licht Decke |  |  |
| K1-B rechts | kurz_1 | raffstore_auf → K1 Raff SO; raffstore_auf → K1 Raff SW |  |  |
|  | kurz_2 | raffstore_ab → K1 Raff SO; raffstore_ab → K1 Raff SW |  |  |
|  | lang_1 | raffstore_lamelle_auf → K1 Raff SO; raffstore_lamelle_auf → K1 Raff SW |  |  |
|  | lang_2 | raffstore_lamelle_ab → K1 Raff SO; raffstore_lamelle_ab → K1 Raff SW |  |  |
|  | lang_stop | raffstore_stop → K1 Raff SO; raffstore_stop → K1 Raff SW |  |  |
| K1-H links | kurz_1 | sequenz → K1 Impulsesequence [K1 Licht Decke dimm-schritt] | ✓ | 2026-12-27 (Paul): schaltet immer 100 %, Stufen entfallen vorerst. |
|  | kurz_2 | sequenz → K1 Impulsesequence [K1 Licht Decke dimm-schritt]; licht_aus → K1 Licht Decke |  |  |
|  | lang_1 | licht_heller → K1 Licht Decke |  |  |
|  | lang_2 | licht_dunkler → K1 Licht Decke |  |  |
|  | lang_stop | licht_dim_stop → K1 Licht Decke |  |  |
| K1-H rechts | kurz_1 | raffstore_auf → K1 Raff SO; raffstore_auf → K1 Raff SW |  |  |
|  | kurz_2 | raffstore_ab → K1 Raff SO; raffstore_ab → K1 Raff SW |  |  |
|  | lang_1 | raffstore_lamelle_auf → K1 Raff SO; raffstore_lamelle_auf → K1 Raff SW |  |  |
|  | lang_2 | raffstore_lamelle_ab → K1 Raff SO; raffstore_lamelle_ab → K1 Raff SW |  |  |
|  | lang_stop | raffstore_stop → K1 Raff SO; raffstore_stop → K1 Raff SW |  |  |

### Kinderzimmer 2 [K2]
| Taster | Event | Aktion | ✓ | Korrektur |
|---|---|---|---|---|
| K2 B links | kurz_1 | sequenz → K2 Impulsesequence [K2 Dimlight dimm-schritt] | ✓ | 2026-12-27 (Paul): schaltet immer 100 %, Stufen entfallen vorerst. |
|  | kurz_2 | licht_aus → K2 Dimlight; sequenz → K2 Impulsesequence [K2 Dimlight dimm-schritt] |  |  |
|  | lang_1 | licht_heller → K2 Dimlight |  |  |
|  | lang_2 | licht_dunkler → K2 Dimlight |  |  |
|  | lang_stop | licht_dim_stop → K2 Dimlight |  |  |
| K2 B rechts | kurz_1 | raffstore_auf → K2 Raff S |  |  |
|  | kurz_2 | raffstore_ab → K2 Raff S |  |  |
|  | lang_1 | raffstore_lamelle_auf → K2 Raff S |  |  |
|  | lang_2 | raffstore_lamelle_ab → K2 Raff S |  |  |
|  | lang_stop | raffstore_stop → K2 Raff S |  |  |
| K2 H links | kurz_1 | sequenz → K2 Impulsesequence [K2 Dimlight dimm-schritt] | ✓ | 2026-12-27 (Paul): schaltet immer 100 %, Stufen entfallen vorerst. |
|  | kurz_2 | licht_aus → K2 Dimlight; sequenz → K2 Impulsesequence [K2 Dimlight dimm-schritt] |  |  |
|  | lang_1 | licht_heller → K2 Dimlight |  |  |
|  | lang_2 | licht_dunkler → K2 Dimlight |  |  |
|  | lang_stop | licht_dim_stop → K2 Dimlight |  |  |
| K2 H rechts | kurz_1 | raffstore_auf → K2 Raff S |  |  |
|  | kurz_2 | raffstore_ab → K2 Raff S |  |  |
|  | lang_1 | raffstore_lamelle_auf → K2 Raff S |  |  |
|  | lang_2 | raffstore_lamelle_ab → K2 Raff S |  |  |
|  | lang_stop | raffstore_stop → K2 Raff S |  |  |

### Küche [KÜ]
| Taster | Event | Aktion | ✓ | Korrektur |
|---|---|---|---|---|
| Kü 1S links | kurz_1 | licht_szene_ein → KÜ Dimlight group |  | 2026-12-27: KÜ Spot Decke bleibt aus (von Kü 3I übertragen). |
|  | kurz_2 | licht_aus → KÜ Dimlight group |  |  |
| Kü 1S rechts | kurz_1 | audio → Zone 1 Source + |  |  |
|  | kurz_2 | audio → Zone 1 off |  |  |
|  | lang_1 | audio → Zone 1 Volume + |  |  |
|  | lang_2 | audio → Zone 1 Volume - |  |  |
| Kü 2F-L links | druck_1 | licht_ein → KÜ Spot Decke |  |  |
|  | druck_2 | licht_aus → KÜ Spot Decke |  |  |
| Kü 2F-L rechts | kurz_1 | audio → Zone 1 Source + |  |  |
|  | kurz_2 | audio → Zone 1 off |  |  |
|  | lang_1 | audio → Zone 1 Volume + |  |  |
|  | lang_2 | audio → Zone 1 Volume - |  |  |
| Kü 2F-R links | kurz_1 | raffstore_auf → KÜ Raff SW |  |  |
|  | kurz_2 | raffstore_ab → KÜ Raff SW |  |  |
|  | lang_1 | raffstore_lamelle_auf → KÜ Raff SW |  |  |
|  | lang_2 | raffstore_lamelle_ab → KÜ Raff SW |  |  |
|  | lang_stop | raffstore_stop → KÜ Raff SW |  |  |
| Kü 2F-R rechts | kurz_1 | raffstore_auf → KÜ Raff NW |  |  |
|  | kurz_2 | raffstore_ab → KÜ Raff NW |  |  |
|  | lang_1 | raffstore_lamelle_auf → KÜ Raff NW |  |  |
|  | lang_2 | raffstore_lamelle_ab → KÜ Raff NW |  |  |
|  | lang_stop | raffstore_stop → KÜ Raff NW |  |  |
| Kü 3I links | kurz_1 | licht_szene_ein → KÜ Dimlight group |  | 2026-12-27: KÜ Spot Decke bleibt aus (beobachtet). |
|  | kurz_2 | licht_aus → KÜ Dimlight group |  |  |
| Kü 3I rechts | kurz_1 | audio → Zone 1 Source + |  |  |
|  | kurz_2 | audio → Zone 1 off |  |  |
|  | lang_1 | audio → Zone 1 Volume + |  |  |
|  | lang_2 | audio → Zone 1 Volume - |  |  |

### Partyraum [PA]
| Taster | Event | Aktion | ✓ | Korrektur |
|---|---|---|---|---|
| PA BA-L links | kurz_1 | sequenz → Sequence [PA Light Decke ein / PA Light Decke aus nach 420s] |  |  |
|  | lang_1 | licht_ein → PA Light Decke |  |  |
|  | druck_2 | licht_aus → PA Light Decke; sequenz → Sequence [PA Light Decke ein / PA Light Decke aus nach 420s] |  |  |
| PA BA-R links | kurz_1 | audio → Zone 6 Source + |  |  |
|  | kurz_2 | audio → Zone 6 off |  |  |
|  | lang_1 | audio → Zone 6 Source + |  |  |
|  | lang_2 | audio → Zone 6 Volume - |  |  |
| PA BA-R rechts | kurz_1 | raffstore_auf → PA Raff |  |  |
|  | kurz_2 | raffstore_ab → PA Raff |  |  |
|  | lang_1 | raffstore_lamelle_auf → PA Raff |  |  |
|  | lang_2 | raffstore_lamelle_ab → PA Raff |  |  |
|  | lang_stop | raffstore_stop → PA Raff |  |  |
| PA GA-O links | kurz_1 | sequenz → Sequence [PA Light Decke ein / PA Light Decke aus nach 420s] |  |  |
|  | kurz_2 | licht_aus → PA Light Decke; sequenz → Sequence [PA Light Decke ein / PA Light Decke aus nach 420s] |  |  |
|  | lang_1 | licht_ein → PA Light Decke |  |  |
|  | lang_2 | intern → Virtueller Schalter Alles aus |  |  |
| PA GA-U links | kurz_1 | audio → Zone 6 Source + |  |  |
|  | kurz_2 | audio → Zone 6 off |  |  |
|  | lang_1 | audio → Zone 6 Volume + |  |  |
|  | lang_2 | audio → Zone 6 Volume - |  |  |
| PA GA-U rechts | kurz_1 | raffstore_auf → PA Raff |  |  |
|  | kurz_2 | raffstore_ab → PA Raff |  |  |
|  | lang_1 | raffstore_lamelle_auf → PA Raff |  |  |
|  | lang_2 | raffstore_lamelle_ab → PA Raff |  |  |
|  | lang_stop | raffstore_stop → PA Raff |  |  |
| PA VR-O links | kurz_1 | sequenz → Sequence [PA Light Decke ein / PA Light Decke aus nach 420s] |  |  |
|  | lang_1 | licht_ein → PA Light Decke |  |  |
|  | druck_2 | licht_aus → PA Light Decke; sequenz → Sequence [PA Light Decke ein / PA Light Decke aus nach 420s] |  |  |
| PA VR-U links | kurz_1 | audio → Zone 6 Source + |  |  |
|  | kurz_2 | audio → Zone 6 off |  |  |
|  | lang_1 | audio → Zone 6 Volume + |  |  |
|  | lang_2 | audio → Zone 6 Volume - |  |  |
| PA VR-U rechts | kurz_1 | raffstore_auf → PA Raff |  |  |
|  | kurz_2 | raffstore_ab → PA Raff |  |  |
|  | lang_1 | raffstore_lamelle_auf → PA Raff |  |  |
|  | lang_2 | raffstore_lamelle_ab → PA Raff |  |  |
|  | lang_stop | raffstore_stop → PA Raff |  |  |

### Schlafzimmer [SZ]
| Taster | Event | Aktion | ✓ | Korrektur |
|---|---|---|---|---|
| SZ H1 links | kurz_1 | sequenz → SZ Impulsesequence [Szene SZ Licht 1 / Szene SZ Licht 2] |  |  |
|  | kurz_2 | sequenz → SZ Impulsesequence [Szene SZ Licht 1 / Szene SZ Licht 2]; szene → SZ Licht 1; szene → SZ Licht 2 |  |  |
|  | lang_1 | licht_heller → SZ Dimlight group LED Bett, LED Komode, Licht Decke |  |  |
|  | lang_2 | licht_dunkler → SZ Dimlight group LED Bett, LED Komode, Licht Decke |  |  |
|  | lang_stop | licht_dim_stop → SZ Dimlight group LED Bett, LED Komode, Licht Decke |  |  |
| SZ H2 links | kurz_1 | audio → Zone 5 Source + |  |  |
|  | kurz_2 | audio → Zone 5 off |  |  |
|  | lang_1 | audio → Zone 5 Volume + |  |  |
|  | lang_2 | audio → Zone 5 Volume - |  |  |
| SZ H2 rechts | kurz_1 | raffstore_auf → SZ Raff SO |  |  |
|  | kurz_2 | raffstore_ab → SZ Raff SO |  |  |
|  | lang_1 | raffstore_lamelle_auf → SZ Raff SO |  |  |
|  | lang_2 | raffstore_lamelle_ab → SZ Raff SO |  |  |
|  | lang_stop | raffstore_stop → SZ Raff SO |  |  |
| SZ L1 links | kurz_1 | audio → Zone 5 Source + |  |  |
|  | kurz_2 | audio → Zone 5 off |  |  |
|  | lang_1 | audio → Zone 5 Volume + |  |  |
|  | lang_2 | audio → Zone 5 Volume - |  |  |
| SZ L1 rechts | kurz_1 | raffstore_auf → SZ Raff SO |  |  |
|  | kurz_2 | raffstore_ab → SZ Raff SO |  |  |
|  | lang_1 | raffstore_lamelle_auf → SZ Raff SO |  |  |
|  | lang_2 | raffstore_lamelle_ab → SZ Raff SO |  |  |
|  | lang_stop | raffstore_stop → SZ Raff SO |  |  |
| SZ L2 links | kurz_1 | licht_ein → SZ Licht Bett links |  |  |
|  | kurz_2 | licht_aus → SZ Licht Bett links |  |  |
|  | lang_2 | licht_aus → ALL/Home Dimlight group |  |  |
| SZ L2 rechts | kurz_1 | sequenz → SZ Impulsesequence [Szene SZ Licht 1 / Szene SZ Licht 2] |  |  |
|  | kurz_2 | sequenz → SZ Impulsesequence [Szene SZ Licht 1 / Szene SZ Licht 2]; szene → SZ Licht 2; szene → SZ Licht 1 |  |  |
|  | lang_1 | licht_heller → SZ Dimlight group LED Bett, LED Komode, Licht Decke |  |  |
|  | lang_2 | licht_dunkler → SZ Dimlight group LED Bett, LED Komode, Licht Decke |  |  |
|  | lang_stop | licht_dim_stop → SZ Dimlight group LED Bett, LED Komode, Licht Decke |  |  |
| SZ R1 links | kurz_1 | sequenz → SZ Impulsesequence [Szene SZ Licht 1 / Szene SZ Licht 2] |  |  |
|  | kurz_2 | sequenz → SZ Impulsesequence [Szene SZ Licht 1 / Szene SZ Licht 2]; szene → SZ Licht 1; szene → SZ Licht 2 |  |  |
|  | lang_1 | licht_heller → SZ Dimlight group LED Bett, LED Komode, Licht Decke |  |  |
|  | lang_2 | licht_dunkler → SZ Dimlight group LED Bett, LED Komode, Licht Decke |  |  |
|  | lang_stop | licht_dim_stop → SZ Dimlight group LED Bett, LED Komode, Licht Decke |  |  |
| SZ R1 rechts | kurz_1 | licht_ein → SZ Licht Bett rechts |  |  |
|  | kurz_2 | licht_aus → SZ Licht Bett rechts |  |  |
|  | lang_2 | licht_aus → ALL/Home Dimlight group |  |  |
| SZ R2 links | kurz_1 | raffstore_auf → SZ Raff SO |  |  |
|  | kurz_2 | raffstore_ab → SZ Raff SO |  |  |
|  | lang_1 | raffstore_lamelle_auf → SZ Raff SO |  |  |
|  | lang_2 | raffstore_lamelle_ab → SZ Raff SO |  |  |
|  | lang_stop | raffstore_stop → SZ Raff SO |  |  |
| SZ R2 rechts | kurz_1 | audio → Zone 5 Source + |  |  |
|  | kurz_2 | audio → Zone 5 off |  |  |
|  | lang_1 | audio → Zone 5 Volume + |  |  |
|  | lang_2 | audio → Zone 5 Volume - |  |  |

### Technikraum [TE]
| Taster | Event | Aktion | ✓ | Korrektur |
|---|---|---|---|---|
| TE 1 links | druck_1 | licht_ein → TE Licht Decke |  |  |
|  | druck_2 | licht_aus → TE Licht Decke |  |  |

### Vorraum [VR]
| Taster | Event | Aktion | ✓ | Korrektur |
|---|---|---|---|---|
| VR TÜ links | druck_2 | licht_aus → ALL/Home Dimlight group; audio → Zone 1 off; audio → Zone 2 off; audio → Zone 3 off; audio → Zone 4 off; audio → Zone 5 off; audio → Zone 6 off; audio → Zone 7 off; audio → Zone 8 off; audio → Zone 9 off |  |  |

### Werkstatt [WE]
| Taster | Event | Aktion | ✓ | Korrektur |
|---|---|---|---|---|
| WE 1 links | druck_1 | licht_ein → WE Licht Decke |  |  |
|  | druck_2 | licht_aus → WE Licht Decke |  |  |
| WE 1 rechts | kurz_1 | audio → Zone 7 Source + |  |  |
|  | kurz_2 | audio → Zone 7 off |  |  |
|  | lang_1 | audio → Zone 7 Volume + |  |  |
|  | lang_2 | audio → Zone 7 Volume - |  |  |

### Wohnzimmer [WZ]
| Taster | Event | Aktion | ✓ | Korrektur |
|---|---|---|---|---|
| WZ 1Bür links | kurz_1 | szene → WZ/EZ Licht 1 |  |  |
|  | kurz_2 | szene → WZ/EZ Licht 1; sequenz → WZ Impulsesequence [Szene WZ/EZ Licht 1 / Szene EZ Licht 2]; szene → WZ Licht Lesen; szene → WZ Licht TV; sequenz → WZ Impulsesequence [Szene WZ/EZ Licht 1 / Szene EZ Licht 2] |  |  |
| WZ 2Büg links | kurz_1 | szene → WZ/EZ Licht 1 |  |  |
|  | kurz_2 | szene → WZ/EZ Licht 1; sequenz → WZ Impulsesequence [Szene WZ/EZ Licht 1 / Szene EZ Licht 2]; szene → WZ Licht Lesen; szene → WZ Licht TV; sequenz → WZ Impulsesequence [Szene WZ/EZ Licht 1 / Szene EZ Licht 2] |  |  |
| WZ 3T-O links | kurz_1 | szene → WZ/EZ Licht 1 |  |  |
|  | kurz_2 | szene → WZ/EZ Licht 1; sequenz → WZ Impulsesequence [Szene WZ/EZ Licht 1 / Szene EZ Licht 2]; szene → WZ Licht Lesen; szene → WZ Licht TV; sequenz → WZ Impulsesequence [Szene WZ/EZ Licht 1 / Szene EZ Licht 2] |  |  |
| WZ 3T-O rechts | kurz_1 | sequenz → [A] Terrasse Sequenz Taster [[A] Terrasse L.M.R. Dimlight group ein / [A] Terrasse L.M.R. Dimlight group aus nach 3600s] |  |  |
|  | kurz_2 | sequenz → [A] Terrasse Sequenz Taster [[A] Terrasse L.M.R. Dimlight group ein / [A] Terrasse L.M.R. Dimlight group aus nach 3600s]; licht_aus → [A] Terrasse M Dimlight; licht_aus → [A] Terrasse L.M.R. Dimlight group |  |  |
|  | lang_1 | licht_ein → [A] Terrasse L.M.R. Dimlight group |  |  |
| WZ 3T-U links | kurz_1 | raffstore_auf → WZ Raff S |  |  |
|  | kurz_2 | raffstore_ab → WZ Raff S |  |  |
|  | lang_1 | raffstore_lamelle_auf → WZ Raff S |  |  |
|  | lang_2 | raffstore_lamelle_ab → WZ Raff S |  |  |
|  | lang_stop | raffstore_stop → WZ Raff S |  |  |
| WZ 3T-U rechts | kurz_1 | audio → Zone 9 Source + |  |  |
|  | kurz_2 | audio → Zone 9 off |  |  |
|  | lang_1 | audio → Zone 9 Volume + |  |  |
|  | lang_2 | audio → Zone 9 Volume - |  |  |
| WZ 4C links | kurz_1 | raffstore_auf → WZ/EZ/KÜ Blinds |  |  |
|  | kurz_2 | raffstore_ab → WZ/EZ/KÜ Blinds |  |  |
| WZ 4C rechts | kurz_1 | sequenz → WZ Impulsesequence [Szene WZ/EZ Licht 1 / Szene EZ Licht 2]; sequenz → WZ Impulsesequence [Szene WZ/EZ Licht 1 / Szene EZ Licht 2] |  |  |
|  | kurz_2 | sequenz → WZ Impulsesequence [Szene WZ/EZ Licht 1 / Szene EZ Licht 2]; sequenz → WZ Impulsesequence [Szene WZ/EZ Licht 1 / Szene EZ Licht 2]; szene → WZ Licht Lesen; szene → WZ Licht TV |  |  |
| WZ 5K links | kurz_2 | licht_aus → WZ/EZ/KÜ ALL Dimlight group; audio → Zone 1 off |  |  |
| WZ 5K rechts | kurz_1 | raffstore_auf → WZ/EZ/KÜ Blinds |  |  |
|  | kurz_2 | raffstore_ab → WZ/EZ/KÜ Blinds |  |  |
|  | lang_1 | raffstore_lamelle_auf → WZ/EZ/KÜ Blinds |  |  |
|  | lang_2 | raffstore_lamelle_ab → WZ/EZ/KÜ Blinds |  |  |
|  | lang_stop | raffstore_stop → WZ/EZ/KÜ Blinds |  |  |

### [A] Terrasse
| Taster | Event | Aktion | ✓ | Korrektur |
|---|---|---|---|---|
| TE 1 links | kurz_1 | sequenz → [A] Terrasse Sequenz Taster [[A] Terrasse L.M.R. Dimlight group ein / [A] Terrasse L.M.R. Dimlight group aus nach 3600s] |  |  |
|  | kurz_2 | licht_aus → [A] Terrasse L.M.R. Dimlight group; sequenz → [A] Terrasse Sequenz Taster [[A] Terrasse L.M.R. Dimlight group ein / [A] Terrasse L.M.R. Dimlight group aus nach 3600s]; licht_aus → [A] Terrasse M Dimlight |  |  |
|  | lang_1 | licht_ein → [A] Terrasse L.M.R. Dimlight group |  |  |
| TE 1 rechts | kurz_1 | audio → Zone 9 Source + |  |  |
|  | kurz_2 | audio → Zone 9 off |  |  |
|  | lang_1 | audio → Zone 9 Volume + |  |  |
|  | lang_2 | audio → Zone 9 Volume - |  |  |

## Raffstore – Fahrzeiten & Lamellen
| Behang | Raum | Auf [s] | Ab [s] | Lamelle [ms] | Schritte | Wendedelay [ms] | ✓ |
|---|---|---|---|---|---|---|---|
| Jalousie | Automatisch Zu Lux | 90.0 | 90.0 | 1400 | 7 | 300 |  |
| SZ Raff SO | Schlafzimmer [SZ] | 40.5 | 40.5 | 1400 | 3 | 300 |  |
| K1 Raff SO | Kinderzimmer 1 [K1] | 40.5 | 40.5 | 1400 | 3 | 300 |  |
| K1 Raff SW | Kinderzimmer 1 [K1] | 52.5 | 52.5 | 1400 | 3 | 300 |  |
| K2 Raff S | Kinderzimmer 2 [K2] | 52.5 | 52.5 | 1400 | 3 | 300 |  |
| KÜ Raff SW | Küche [KÜ] | 40.5 | 40.5 | 1400 | 3 | 300 |  |
| KÜ Raff NW | Küche [KÜ] | 40.5 | 40.5 | 1400 | 3 | 300 |  |
| EZ Raff SO | Esszimmer [EZ] | 40.5 | 40.5 | 1400 | 3 | 300 |  |
| EZ Raff SW | Esszimmer [EZ] | 40.5 | 40.5 | 1400 | 3 | 300 |  |
| EZ Raff SW Tür | Esszimmer [EZ] | 64.0 | 64.0 | 1400 | 3 | 300 |  |
| WZ Raff S | Wohnzimmer [WZ] | 64.0 | 64.0 | 1400 | 3 | 300 |  |
| PA Raff | Partyraum [PA] | 40.5 | 40.5 | 1400 | 3 | 300 |  |

## Heizung (FBH) – Sollwerte
| Heizkreis | Raum | Komfort °C | Nacht °C | Frost °C | Hyst. K | ✓ |
|---|---|---|---|---|---|---|
| SZ Heating logic | Schlafzimmer [SZ] | 23.0 | 16.0 | 5.0 | 0.5 |  |
| K1 Heating logic | Kinderzimmer 1 [K1] | 28.0 | 16.0 | 5.0 | 0.5 |  |
| K2 Heating logic | Kinderzimmer 2 [K2] | 28.0 | 16.0 | 5.0 | 0.5 |  |
| BÜr Heating logic | Büro [BÜr] | 23.0 | 16.0 | 5.0 | 0.5 |  |
| BÜg Heating logic | Bügelraum [BÜg] | 23.0 | 16.0 | 5.0 | 0.5 |  |
| KÜ Heating logic | Küche [KÜ] | 28.0 | 16.0 | 5.0 | 0.5 |  |
| EZ Heating logic | Esszimmer [EZ] | 23.0 | 16.0 | 5.0 | 0.5 |  |
| WZ Heating logic | Wohnzimmer [WZ] | 23.0 | 16.0 | 5.0 | 0.5 |  |
| TE Heating logic | Technikraum [TE] | 28.0 | 16.0 | 5.0 | 0.5 |  |
| WE Heating logic | Werkstatt [WE] | 23.0 | 16.0 | 5.0 | 0.5 |  |
| PA Heating logic | Partyraum [PA] | 23.0 | 16.0 | 5.0 | 0.5 |  |

## Szenen – gespeicherte Dimmwerte
| Szene | Raum | Licht = Wert | ✓ |
|---|---|---|---|
| SZ Licht 1 | Schlafzimmer [SZ] | SZ LED Stripes Komode=18; SZ LED Stripes Bett=0; SZ Licht Decke=23 |  |
| SZ Licht 2 | Schlafzimmer [SZ] | SZ Licht Decke=100; SZ LED Stripes Bett=0; SZ LED Stripes Komode=60 |  |
| BA Licht 1 | Bad [BA] | BA Licht Decke=100; BA LED Stripes Badewanne=100; BA LED Stripes Dusche=100 |  |
| BA Licht 2 | Bad [BA] | BA Licht Decke=22; BA LED Stripes Badewanne=20; BA LED Stripes Dusche=20; BA Licht Spiegel links=0; BA Licht Spiegel rechts=0 |  |
| WZ/EZ Licht 1 | Wohnzimmer [WZ] | WZ LED Stripes Decke=65; EZ LED Stripes Decke=75; KÜ LED Stripes Decke=66; WZ Decke=0; EZ Licht Decke=0; WZ LED Stripes Wand=34 |  |
| EZ Licht 2 | Wohnzimmer [WZ] | EZ Licht Decke=100 |  |
| WZ Licht TV | Wohnzimmer [WZ] | WZ LED Stripes Decke=11; WZ Decke=0; EZ Licht Decke=0; EZ LED Stripes Decke=0; KÜ LED Stripes Decke=0; WZ LED Stripes Wand=11; KÜ Licht Decke=0; KÜ Spot Decke=0 |  |
| WZ Licht Lesen | Wohnzimmer [WZ] | WZ Decke=100; WZ LED Stripes Decke=11; WZ LED Stripes Wand=11; EZ Licht Decke=0; EZ LED Stripes Decke=0; KÜ LED Stripes Decke=0; KÜ Licht Decke=0; KÜ Spot Decke=0 |  |
| Scene |  |  |  |

## Zeitpläne (zeitgesteuert – in der Taster-Logik NICHT enthalten)
| Scheduler | Zeit | Tage | Event | ✓ |
|---|---|---|---|---|
| Scheduler | 09:00:00 | täglich | Trigger |  |
|  | 10:00:00 | täglich | Trigger |  |
|  | 11:00:00 | täglich | Trigger |  |
| WZ Scheduler | 07:30:00 | täglich | Raff Auf Morgen |  |
| Scheduler FBH | 07:00:00 | täglich | FBH Aus |  |
|  | 17:00:00 | täglich | FBH Aus |  |
|  | 17:00:00 | täglich | FBH Aus abend |  |
|  | 16:00:00 | täglich | FBH Ein abend |  |
|  | 06:00:00 | täglich | FBH Ein |  |
|  | 16:00:00 | täglich | FBH Ein |  |
| SZ Scheduler | 08:00:00 | täglich | SZ Raff auf Morgen |  |
|  | 20:00:00 | täglich | SZ Raff zu Abend |  |

## Zeitlichter (ein → nach Dauer aus)
| Name | Ziel | Dauer [s] | ✓ |
|---|---|---|---|
| Sequenz | K2 Dimlight | 1 |  |
| Sequence | PA Light Decke | 420 |  |
| GA Sequenz Hauptlicht | Ga Hauptlicht | 600 |  |
| GA Sequenz Gehlicht | GA Gehlicht | 600 |  |
| [A] Tor Sequenz Taster | [A] Tor Dimlight | 600 |  |
| [A] Tor Sequenz Bewegung | [A] Tor Dimlight | 180 |  |
| [A] Eingang Sequenz | [A] Eingang Dimlight | 180 |  |
| [A] Esszimmer Sequenz Taster | [A] Esszimmer Dimlight | 180 |  |
| [A] Esszimmer Sequenz Bewegung | [A] Esszimmer Dimlight | 180 |  |
| Ost Sequenz | [A] Ost Dimlight | 600 |  |

## Windalarm (Schutzfunktion – erhalten!)
| Logik | Schwelle [m/s] | Anlauf [s] | Nachlauf [s] | Fährt | ✓ |
|---|---|---|---|---|---|
| [WindA] WZ Windalarm Logic | 14.4 | 5.0 | 60.0 | WZ Raff S |  |
| [WindA] ALL Windalarm Logic | 20 | 5.0 | 60.0 | [WindA] ALL Blinds group bis auf Wohnzimmer |  |
---

## Energie / PV-Überschuss

> Eigener, später zu migrierender Strang. Werte aus Export – beim Inbetriebnehmen verifizieren.

### DMX-Überschusskanäle (Heizstab-Ansteuerung)
| DMX-Kanal | Funktion | ✓ | Korrektur |
|---|---|---|---|
| 50 | Überschuss L1 warmwasser |  |  |
| 51 | Überschuss L2 Warmwasser |  |  |
| 52 | Überschuss L3 Warmwasser |  |  |
| 53 | Überschuss L1 heizung |  |  |

### Heizstabregelung (Überschuss-folgender Regler)

**Funktionsweise (Soll):** Kaskaden-/Prioritätsstaffelung des PV-Überschusses:
1. erste 1000 W Überschuss → **Warmwasser L1** (bis 100 %)
2. nächste 1000 W → **Warmwasser L2**
3. nächste 1000 W → **Warmwasser L3**
4. verbleibender Überschuss → **Heizungswasser L1**

Jede Stufe setzt erst ein, wenn die vorige gesättigt ist (Reihenfolge = Priorität). Die Tabelle unten zeigt die rekonstruierten Reglerparameter pro Stufe — die Staffelung selbst ist Soll-Verhalten und beim Nachbau explizit so umzusetzen. *(Offene Frage: L2-Stufe ggf. erst ab 100 W statt 1000 W — siehe Rückfrage.)*

| Regler | Offset [W] | Dimmerleistung [W] | Faktor | Treibt | ✓ |
|---|---|---|---|---|---|
| JavaScript Heizstabregelung Warmwasser L1 | -50.0 | -1000.0 | 40.0 | Überschuss .PERCENT_1; Mittelwert .INPUT2; L1 Warmwasser Dimmer Leistung .ANALOGUE_IN |  |
| JavaScript Heizstabregelung Warmwasser L2 | -60.0 | -1000.0 | 40.0 | Überschuss .PERCENT_2; Mittelwert .INPUT3; L2 Warmwasser Dimmer Leistung .ANALOGUE_IN |  |
| JavaScript Heizstabregelung Warmwasser L3 | -70.0 | -1000.0 | 40.0 | Überschuss .PERCENT_3; Mittelwert .INPUT; L3 Warmwasser Dimmer Leistung .ANALOGUE_IN; Überschuss .PERCENT_4 |  |
| JavaScript Heitzstabregelung Heitzungswasser L1 | -45.0 | -1000.0 | 20.0 | L1 Heitzungswasser Dimmer Leistung .ANALOGUE_IN |  |

### Smart-Grid / Wärmepumpe (Schwellwertschalter)
| Schwellwertschalter | ✓ | Korrektur |
|---|---|---|
| Schwellwertschalter Heitzungswasser |  |  |
| Wärmepumpe Anheben Schwellwertschalter |  |  |
| Schwellwertschalter  100% WW Dim L1 L2 L3 |  |  |
| Schwellwertschalter 0W L3 Smart Grid |  |  |
| Schwellwertschalter Haupt -30 |  |  |

### Zähler & Messpunkte & Erzeugung
| Komponente | Typ | ✓ |
|---|---|---|
| Modbus Zähler Gateway | modbusgateway |  |
| Schneider Zähler iEM 3155 Heizung | schneiderIEM3100 |  |
| Schneider Zähler iEM 3155 Hauptzähler | schneiderIEM3100 |  |
| Schneider Zähler iEM 3155 Heitzpatrone Warmwasser | schneiderIEM3100 |  |
| Leistung Hauptzähler | Messpunkt power |  |
| Energie Import | Messpunkt energy |  |
| Energie | Messpunkt energy |  |
| Leistung Heizungszähler | Messpunkt power |  |
| Energie | Messpunkt energy |  |
| Leistung Wechselrichter | Messpunkt power |  |
| Außentemperatur alt | Messpunkt temperature |  |
| Aussentemperatur neu | Messpunkt temperature |  |
| Leistung | Messpunkt power |  |
| Messpunkt (Variabel) | Messpunkt variable |  |
| Strom | Messpunkt current |  |
| Energie-Management Server | server |  |
| Haus | plant |  |
| Neue Anlage | plant |  |
| SunSpec [Wechselrichter] | sunspec |  |
| SunSpec | sunspec |  |

---

## Umwelt-Automatik

### Wetter / Sonne
| Komponente | Typ | ✓ |
|---|---|---|
| Suntracker | suntracker |  |
| Elsner Wetterstation PO3-3 | ElsnerPO33 |  |

### Daylight / Lichttimer
| Logik | Raum | ✓ |
|---|---|---|
| GA Daylight control | Gang [GA] |  |
| GA Daylight control | WC Privat [WCp] |  |
| Light Timer Control Logic | [A] Terrasse |  |

### Umwelt-Schwellwerte (Lux / Uhrzeit / Saison)
| Schwellwertschalter | ✓ | Korrektur |
|---|---|---|
| Schwellwertschalter Lux Dämmerung |  |  |
| Schwellwertschalter Uhrzeit 1 |  |  |
| Schwellwertschalter Uhrzeit 2 |  |  |
| Schwellwertschalter Uhrzeit 3 |  |  |
| Schwellwertschalter Lux Sommer Süd |  |  |
| Schwellwertschalter Winteranfang |  |  |
| Schwellwertschalter Winterende |  |  |

---

## Audio-Zonen & Türöffner
| Komponente | Detail | ✓ |
|---|---|---|
| Squeezebox 215 | 192.168.0.215 |  |
| Squeezebox 216 | 192.168.0.216 |  |
| Squeezebox 217 | 192.168.0.217 |  |
| Squeezebox 218 | 192.168.0.218 |  |
| Glocke | Türöffner |  |
| Timer (QuartzSchedule) |  |  |
| Time notifier HH (timenotifier) |  |  |
| Time notifier MM (timenotifier) |  |  |
| Timer (QuartzSchedule) | [A] Terrasse |  |

---

## NEU entdeckt: Abend-/Saison-Automatik (nicht Teil der ursprünglichen Liste)

> Beim erneuten Durchgehen der Gatter-Logik gefunden. Werte sind sichere Rohbefunde aus dem Export;
> die genaue Polung (kleiner/größer als Schwelle) ist NICHT eindeutig ableitbar — bitte am System verifizieren.

| Automatik | Beschreibung | ✓ | Korrektur |
|---|---|---|---|
| Fenster-Status | AND aller Fenster-/Türkontakte (K53 ch8-16, K54 ch1-9) → Status „Fenster offen". Keine Verbraucherlogik gefunden — nur Anzeige. |  |  |
| Abend-Beschattung | Lux Dämmerung + Uhrzeit-Fenster (0-18h / 21h / 0-21h) fährt WZ/EZ/KÜ Blinds + PA Raff automatisch runter. |  |  |
| Heizsaison-Umschaltung | Winteranfang/-ende (Schwellen 9 bzw. 4) schaltet „Scheduler FBH" saisonal — erklärt die früher aufgefallenen überlappenden FBH-Zeiten. |  |  |
| Sommer-Beschattung | Lux Sommer Süd (80000) + 23°C beeinflusst eine Ausnahme-Raffstore-Gruppe „alle bis auf Kind 1-2". |  |  |
| Smart-Grid-Kombi | „100% WW Dim" + „0W L3 Smart Grid" kombiniert — Zielwirkung im Export nicht bis zum Ende auflösbar. |  |  |
| Türkontakt EZ (korrigiert) | Tür offen → Raffstore „EZ Raff SW Tür" fährt auf. Original über Windalarm-Zweckentfremdung gelöst — beim Nachbau direkt verdrahten, nicht über Windalarm. |  |  |
| Bewegungsmelder | K8.3 (GA Decke), K8.4 (WZ Decke), K53.3 (VR Decke), K53.4 ([A] Süd), K53.5 ([A] Esszimmer), K53.6 ([A] Eingang), K54.16 ([A] Tor) sind Bewegungsmelder, keine Kontakte. | ✓ | 2026-12-27 von Paul bestätigt. |
| Innenlicht-Automatik | VR Dimlight: Bewegung K53.3, aus nach 60 s. WZ Licht Gang: Bewegung K8.4, aus nach 120 s. WCö Dimlight: an solange K14.2 ON, aus 20 s nach OFF. |  | 2026-12-27: aus der Aufzeichnung gemessen (VR 6 von 6, WZ 10 von 11, WCö nur 1 Messung). Im Trockenlauf abgebildet. Nur tagsüber gemessen. |
| Außenlicht Tor/Eingang/Esszimmer | Bewegung UND Dämmerung (Lux 25/26) startet Zeitlicht-Sequenz. Reine „nur bei Dunkelheit"-Logik. |  |  |
| Wärmepumpe „Anheben" | PV-Überschuss-Schwelle löst über Verzögerer einen realen Relaisausgang (Garage K57.1) aus — SG-Ready-Boost. Bisher nicht dokumentiert, unbedingt migrieren. | ✓ | 2026-12-27: K57.1 von Paul bestätigt. Modbus-Adresse 16 (nicht 0, das wäre K56.1). |
| Garage 750-559 (4x AO) | Kein Verbraucher im Export gefunden. Vor Ort verifizieren, ob genutzt. |  |  |
