# DIN 15020-1 – hinterlegte Tabellenwerte (zum Gegenprüfen)

Diese Werte verwendet der Ingenieurs-Rechner ab Version 0.17.0 in den Rechnern „Seiltrieb – Seil- und Rollendurchmesser“ und „Seiltrieb – Seiltrommel“ (Datei `ingrechner/calculators/maschinenbau/_seil.py`). Sie stammen aus der Fachliteratur und sind gegen die Originalnorm DIN 15020-1:1974-02 zu prüfen. Abweichungen bitte mit Tabelle, Zeile und richtigem Wert melden.

In der Literatur bereits bestätigt (Beispielrechnung R. Verreet, „Die Auslegung des Seiltriebes nach DIN 15 020“): c = 0,132 (5m, nicht drehungsfrei), c = 0,150 (5m, drehungsfrei), c = 0,118 (4m, 1960 N/mm² → Wert für 1570 N/mm²), h₁ = 22,4 / 25 (4m, Trommel / Seilrolle), h₂ = 1,12 bei w = 7.

## Tabelle 1 – Triebwerkgruppe

| Lastkollektiv | V006<br>bis 0,125 h | V012<br>0,125 … 0,25 h | V025<br>0,25 … 0,5 h | V05<br>0,5 … 1 h | V1<br>1 … 2 h | V2<br>2 … 4 h | V3<br>4 … 8 h | V4<br>8 … 16 h | V5<br>über 16 h |
|---|---|---|---|---|---|---|---|---|---|
| 1 – leicht (k ≤ 0,53) | 1Em | 1Em | 1Dm | 1Cm | 1Bm | 1Am | 2m | 3m | 4m |
| 2 – mittel (0,53 < k ≤ 0,67) | 1Em | 1Dm | 1Cm | 1Bm | 1Am | 2m | 3m | 4m | 5m |
| 3 – schwer (0,67 < k ≤ 0,85) | 1Dm | 1Cm | 1Bm | 1Am | 2m | 3m | 4m | 5m | 5m |
| 4 – sehr schwer (0,85 < k ≤ 1) | 1Cm | 1Bm | 1Am | 2m | 3m | 4m | 5m | 5m | 5m |

Bei Transport gefährlicher Güter: eine Triebwerkgruppe höher, mindestens 2m.

## Tabelle 2 – Beiwert c in mm/√N  (d_min = c·√S)

| Triebwerkgruppe | nicht drehungsfrei 1570 | 1770 | 1960 | drehungsfrei 1570 | 1770 | 1960 |
|---|---|---|---|---|---|---|
| 1Em | 0,0670 | 0,0630 | 0,0600 | 0,0710 | 0,0670 | 0,0630 |
| 1Dm | 0,0710 | 0,0670 | 0,0630 | 0,0750 | 0,0710 | 0,0670 |
| 1Cm | 0,0750 | 0,0710 | 0,0670 | 0,0800 | 0,0750 | 0,0710 |
| 1Bm | 0,0800 | 0,0750 | 0,0710 | 0,0850 | 0,0800 | 0,0750 |
| 1Am | 0,0850 | 0,0800 | 0,0750 | 0,0900 | 0,0850 | 0,0800 |
| 2m | 0,0950 | 0,0900 | 0,0850 | 0,1060 | 0,1000 | 0,0950 |
| 3m | 0,1060 | – | – | 0,1180 | – | – |
| 4m | 0,1180 | – | – | 0,1320 | – | – |
| 5m | 0,1320 | – | – | 0,1500 | – | – |

„–“: Festigkeit in dieser Gruppe nicht angesetzt – der Rechner verwendet dann den Wert für 1570 N/mm².

## Tabelle 4 – Beiwert h₁  (D_min = h₁·h₂·d)

| Triebwerkgruppe | Trommel nicht drehungsfrei | Trommel drehungsfrei | Seilrolle nicht drehungsfrei | Seilrolle drehungsfrei | Ausgleichsrolle nicht drehungsfrei | Ausgleichsrolle drehungsfrei |
|---|---|---|---|---|---|---|
| 1Em | 10 | 11,2 | 11,2 | 12,5 | 10 | 11,2 |
| 1Dm | 11,2 | 12,5 | 12,5 | 14 | 10 | 11,2 |
| 1Cm | 12,5 | 14 | 14 | 16 | 12,5 | 14 |
| 1Bm | 14 | 16 | 16 | 18 | 12,5 | 14 |
| 1Am | 16 | 18 | 18 | 20 | 14 | 16 |
| 2m | 18 | 20 | 20 | 22,4 | 14 | 16 |
| 3m | 20 | 22,4 | 22,4 | 25 | 16 | 18 |
| 4m | 22,4 | 25 | 25 | 28 | 16 | 18 |
| 5m | 25 | 28 | 28 | 31,5 | 18 | 20 |

## Tabelle 5 – Beiwert h₂ und Biegewechsel w

| Biegewechsel w | h₂ Seilrolle | h₂ Trommel, Ausgleichsrolle |
|---|---|---|
| ≤ 5 | 1 | 1 |
| 6 … 9 | 1,12 | 1 |
| ≥ 10 | 1,25 | 1 |

Zählweise: Seiltrommel w = 1, Seilrolle mit gleichsinniger Biegung w = 2, Seilrolle mit Gegenbiegung w = 4, Ausgleichsrolle w = 0.

## Weitere Annahmen

- Seil-Nenndurchmesser (mm): 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 16, 18, 19, 20, 22, 24, 26, 28, 30, 32, 34, 36, 38, 40, 42, 44, 46, 48, 50, 52, 54, 56, 60, 64, 68, 72
- Trommel- und Rollendurchmesser: Normzahlreihe R20 (mm): 80, 90, 100, 112, 125, 140, 160, 180, 200, 224, 250, 280, 315, 355, 400, 450, 500, 560, 630, 710, 800, 900, 1000, 1120, 1250, 1400, 1600, 1800, 2000, 2240, 2500, 2800, 3150
- Gewählter Seildurchmesser höchstens 25 % über d_min (sonst Warnung).
- Rillenradius r = 0,53·d; Rillensteigung (Richtwert) p ≈ 1,1·d; Schrägzug ≤ 4°; mindestens 2 Sicherheitswindungen.
