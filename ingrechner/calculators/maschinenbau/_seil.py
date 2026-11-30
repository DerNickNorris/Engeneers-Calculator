"""Gemeinsame Grundlagen der Seiltrieb-Rechner nach DIN 15020-1 (Hebezeuge – Grundsätze für Seiltriebe).

Die Tabellenwerte sind aus der Fachliteratur übernommen (Aufbau der DIN 15020-1:1974-02, Tabellen 1, 2, 4, 5).
Vor Verwendung in Nachweisen gegen die Originalnorm prüfen – siehe ``TABELLEN_STAND``.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

TABELLEN_STAND = (
    "Tabellenwerte DIN 15020-1 aus der Fachliteratur übernommen – vor Verwendung in Nachweisen gegen die "
    "Originalnorm prüfen."
)

GRUPPEN = ["1Em", "1Dm", "1Cm", "1Bm", "1Am", "2m", "3m", "4m", "5m"]

# Laufzeitklassen: Schlüssel, mittlere Laufzeit je Tag (Text), Obergrenze in h (für die Einordnung)
LAUFZEIT = [("V006", "bis 0,125 h", 0.125), ("V012", "0,125 … 0,25 h", 0.25), ("V025", "0,25 … 0,5 h", 0.5),
            ("V05", "0,5 … 1 h", 1), ("V1", "1 … 2 h", 2), ("V2", "2 … 4 h", 4), ("V3", "4 … 8 h", 8),
            ("V4", "8 … 16 h", 16), ("V5", "über 16 h", math.inf)]

# Lastkollektive: Schlüssel, Kurzname, Erläuterung, kubischer Mittelwert k
LASTKOLLEKTIV = [
    ("L1", "1 – leicht", "Nur ausnahmsweise die größte Last, laufend nur sehr kleine Lasten.", "k ≤ 0,53"),
    ("L2", "2 – mittel", "Etwa gleich häufig kleine, mittlere und größte Lasten.", "0,53 < k ≤ 0,67"),
    ("L3", "3 – schwer", "Wiederholt die größte Last, laufend mittlere Lasten.", "0,67 < k ≤ 0,85"),
    ("L4", "4 – sehr schwer", "Regelmäßig die größte Last und Lasten nahe der größten.", "0,85 < k ≤ 1"),
]

# Tabelle 1: Triebwerkgruppe aus Lastkollektiv (Zeile) und Laufzeitklasse (Spalte V006 … V5)
_T1 = {
    "L1": ["1Em", "1Em", "1Dm", "1Cm", "1Bm", "1Am", "2m", "3m", "4m"],
    "L2": ["1Em", "1Dm", "1Cm", "1Bm", "1Am", "2m", "3m", "4m", "5m"],
    "L3": ["1Dm", "1Cm", "1Bm", "1Am", "2m", "3m", "4m", "5m", "5m"],
    "L4": ["1Cm", "1Bm", "1Am", "2m", "3m", "4m", "5m", "5m", "5m"],
}

# Tabelle 2: Beiwert c in mm/√N
# nicht drehungsfreie Seile (1570, 1770, 1960 N/mm²) | drehungsfreie/-arme Seile (1570, 1770, 1960 N/mm²);
# None: Festigkeit in dieser Gruppe nicht angesetzt -> Wert der Festigkeit 1570 N/mm² verwenden.
_C = {
    "1Em": ((0.0670, 0.0630, 0.0600), (0.0710, 0.0670, 0.0630)),
    "1Dm": ((0.0710, 0.0670, 0.0630), (0.0750, 0.0710, 0.0670)),
    "1Cm": ((0.0750, 0.0710, 0.0670), (0.0800, 0.0750, 0.0710)),
    "1Bm": ((0.0800, 0.0750, 0.0710), (0.0850, 0.0800, 0.0750)),
    "1Am": ((0.0850, 0.0800, 0.0750), (0.0900, 0.0850, 0.0800)),
    "2m": ((0.0950, 0.0900, 0.0850), (0.1060, 0.1000, 0.0950)),
    "3m": ((0.1060, None, None), (0.1180, None, None)),
    "4m": ((0.1180, None, None), (0.1320, None, None)),
    "5m": ((0.1320, None, None), (0.1500, None, None)),
}
FESTIGKEITEN = (1570, 1770, 1960)

# Tabelle 4: Beiwert h1 – (Seiltrommel, Seilrolle, Ausgleichsrolle) je (nicht drehungsfrei, drehungsfrei)
_H1 = {
    "1Em": ((10, 11.2), (11.2, 12.5), (10, 11.2)),
    "1Dm": ((11.2, 12.5), (12.5, 14), (10, 11.2)),
    "1Cm": ((12.5, 14), (14, 16), (12.5, 14)),
    "1Bm": ((14, 16), (16, 18), (12.5, 14)),
    "1Am": ((16, 18), (18, 20), (14, 16)),
    "2m": ((18, 20), (20, 22.4), (14, 16)),
    "3m": ((20, 22.4), (22.4, 25), (16, 18)),
    "4m": ((22.4, 25), (25, 28), (16, 18)),
    "5m": ((25, 28), (28, 31.5), (18, 20)),
}

# Seil-Nenndurchmesser (übliche Reihe der Drahtseilnormen) in mm
SEIL_NENN = [3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 16, 18, 19, 20, 22, 24, 26, 28, 30, 32, 34, 36, 38, 40, 42,
             44, 46, 48, 50, 52, 54, 56, 60, 64, 68, 72]
# Rollen- und Trommeldurchmesser: Normzahlreihe R20 (DIN 323), wie Seilrollen nach DIN 15061-1, in mm
ROLLEN_NENN = [80, 90, 100, 112, 125, 140, 160, 180, 200, 224, 250, 280, 315, 355, 400, 450, 500, 560, 630, 710,
               800, 900, 1000, 1120, 1250, 1400, 1600, 1800, 2000, 2240, 2500, 2800, 3150]

RILLENRADIUS = 0.53       # r = 0,53·d
SCHRAEGZUG_MAX = 4.0      # zulässiger Schrägzug an Rillentrommel und Seilrolle in Grad


def gruppe(lastkollektiv: str, laufzeit: str) -> str:
    """Triebwerkgruppe nach Tabelle 1."""
    idx = [k for k, *_ in LAUFZEIT].index(laufzeit)
    return _T1[lastkollektiv][idx]


def gefahrgut_gruppe(g: str) -> str:
    """Transport gefährlicher Güter: eine Triebwerkgruppe höher, mindestens 2m."""
    i = min(GRUPPEN.index(g) + 1, len(GRUPPEN) - 1)
    return GRUPPEN[max(i, GRUPPEN.index("2m"))]


def beiwert_c(g: str, festigkeit: int, drehungsfrei: bool) -> tuple[float, int]:
    """Beiwert c in mm/√N und die dafür angesetzte Festigkeit (in 3m … 5m stets 1570 N/mm²)."""
    werte = _C[g][1 if drehungsfrei else 0]
    i = FESTIGKEITEN.index(festigkeit)
    if werte[i] is None:
        return werte[0], FESTIGKEITEN[0]
    return werte[i], festigkeit


def beiwert_h1(g: str, drehungsfrei: bool) -> tuple[float, float, float]:
    """h1 für (Seiltrommel, Seilrolle, Ausgleichsrolle)."""
    j = 1 if drehungsfrei else 0
    return tuple(t[j] for t in _H1[g])  # type: ignore[return-value]


def beiwert_h2(w: int) -> float:
    """h2 für Seilrollen nach der Zahl der Biegewechsel w (Trommel und Ausgleichsrolle: h2 = 1)."""
    if w <= 5:
        return 1.0
    if w <= 9:
        return 1.12
    return 1.25


def biegewechsel(n_gleich: int, n_gegen: int) -> int:
    """w = 1 (Trommel) + 2 je Seilrolle mit gleichsinniger + 4 je Seilrolle mit gegensinniger Biegung."""
    return 1 + 2 * n_gleich + 4 * n_gegen


def naechster(reihe: list[float], x: float) -> float | None:
    return next((v for v in reihe if v >= x - 1e-9), None)


@dataclass
class Seiltrieb:
    """Ergebnis der Durchmesserermittlung nach DIN 15020-1."""

    gruppe: str
    c: float
    R_c: int
    d_min: float
    d: float
    w: int
    h1: tuple[float, float, float]
    h2: float
    D_min: tuple[float, float, float]      # Trommel, Seilrolle, Ausgleichsrolle
    D: tuple[float | None, float | None, float | None]


def auslegen(S_N: float, g: str, festigkeit: int, drehungsfrei: bool, n_gleich: int, n_gegen: int,
             d_wahl: float | None = None) -> Seiltrieb:
    c, R_c = beiwert_c(g, festigkeit, drehungsfrei)
    d_min = c * math.sqrt(S_N)
    d = d_wahl if d_wahl else naechster(SEIL_NENN, d_min)
    if d is None:
        raise ValueError(f"Seildurchmesser {d_min:.1f} mm liegt über der hinterlegten Normreihe (max. 72 mm).")
    w = biegewechsel(n_gleich, n_gegen)
    h1 = beiwert_h1(g, drehungsfrei)
    h2 = beiwert_h2(w)
    D_min = (h1[0] * d, h1[1] * h2 * d, h1[2] * d)
    D = tuple(naechster(ROLLEN_NENN, x) for x in D_min)
    return Seiltrieb(g, c, R_c, d_min, d, w, h1, h2, D_min, D)  # type: ignore[arg-type]


# ------------------------------------------------------------------ Flaschenzug / Trommel
def flaschenzug_wirkungsgrad(n_e: int, eta_r: float) -> float:
    """η_F = (1 − η_R^n) / (n · (1 − η_R)) für n tragende Stränge je Seilende."""
    if n_e <= 1 or eta_r >= 1:
        return 1.0
    return (1 - eta_r**n_e) / (n_e * (1 - eta_r))


def rillensteigung(d: float) -> float:
    """Rillensteigung p ≈ 1,1·d, auf 0,5 mm aufgerundet."""
    return math.ceil(1.1 * d * 2 - 1e-9) / 2


@dataclass
class Trommel:
    L_S: float        # aufzuwickelnde Seillänge je Seilende in m
    w_N: float        # Nutzwindungen je Seilende
    w: int            # Windungen gesamt je Seilende (aufgerundet)
    p: float          # Rillensteigung mm
    l_W: float        # Rillenlänge je Seilende mm
    L: float          # Trommellänge mm


def trommel(D: float, d: float, H: float, n_e: int, z: int, w_sich: float, w_bef: float, p: float | None,
            rand: float, mitte: float) -> Trommel:
    """Trommelgeometrie: D Seilmitte in mm, H Hubhöhe in m, n_e Stränge je Seilende, z Seilenden."""
    p = p or rillensteigung(d)
    L_S = H * n_e
    w_N = L_S * 1000 / (math.pi * D)
    w = math.ceil(w_N + w_sich + w_bef - 1e-9)
    l_W = w * p
    L = z * l_W + 2 * rand + (mitte if z == 2 else 0)
    return Trommel(L_S, w_N, w, p, l_W, L)
