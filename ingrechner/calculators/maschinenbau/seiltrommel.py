"""Seiltrommel: Seillänge, Windungen, Rillensteigung, Trommellänge, Wanddicke (Ringdruck), Schrägzug, Moment, Drehzahl."""

from __future__ import annotations

import math

from ingrechner.core.model import Calculator, ChoiceField, NumberField
from ingrechner.core.svg import ACCENT, INK, MUTED, Svg
from ingrechner.core.units import Q_, fmt_num

from . import _seil as sl
from .seilzugkraft import SEILENDEN

# Zulässige Druckspannung (Ringdruck) der Trommelwand – Richtwerte in N/mm²
WERKSTOFF = {"s235": ("S235JR (geschweißt)", 100), "s355": ("S355J2 (geschweißt)", 140),
             "gjs": ("EN-GJS-400-15 (Guss)", 100), "gjl": ("EN-GJL-250 (Guss)", 70)}
STEIGUNG = [("auto", "Richtwert p ≈ 1,1·d"), ("frei", "Rillensteigung vorgeben")]


def _geometrie(raw) -> sl.Trommel:
    d = float(raw["d"])
    p = float(raw["p"]) if raw["pwahl"] == "frei" else None
    z = int(raw["z"])
    n = int(round(float(raw["n"])))
    return sl.trommel(float(raw["D"]), d, float(raw["H"]), max(n // z, 1), z, float(raw["wS"]), float(raw["wB"]), p,
                      float(raw["rand"]), float(raw["mitte"]))


class Seiltrommel(Calculator):
    id = "mb.seiltrommel"
    title = "Seiltrieb – Seiltrommel"
    category = "Maschinenbau"
    description = (
        "Vordimensionierung einer einlagigen Rillentrommel: aufzuwickelnde Seillänge, Windungszahl mit Sicherheits- "
        "und Befestigungswindungen, Rillensteigung, Rillen- und Trommellänge (einfach oder Zwilling), Wanddicke aus "
        "dem Ringdruck, Schrägzug zur ersten Seilrolle sowie Trommelmoment, -drehzahl und -leistung. Die Skizze "
        "zeigt alle Maße mit den aktuellen Werten."
    )
    norm = "L_S = n_e·H;  w = L_S/(π·D) + w_S + w_B;  L = z·w·p + Zuschläge;  σ_D = S/(p·s);  DIN 15020-1 (Schrägzug ≤ 4°)"
    keywords = ("seiltrommel", "trommel", "rillentrommel", "seiltrieb", "din 15020", "windungen", "rillensteigung",
                "trommellänge", "wanddicke", "schrägzug", "ablenkwinkel", "hubwerk", "kran", "zwillingstrommel",
                "seilwinde", "leitzug", "seilzug")

    fields = [
        NumberField("d", "Seil-Nenndurchmesser", "d", "mm", 14, min=2, max=120, decimals=1),
        NumberField("D", "Trommeldurchmesser (Seilmitte)", "D", "mm", 315, min=20, decimals=0),
        NumberField("S", "Größte Seilzugkraft", "S", "kN", 13, min=0, decimals=3),
        NumberField("H", "Hubhöhe", "H", "m", 10, min=0, decimals=2),
        NumberField("n", "Tragende Seilstränge gesamt", "n", "", 4, min=1, max=24, min_inclusive=True, decimals=0),
        ChoiceField("z", "Seilenden an der Trommel", SEILENDEN, "1"),
        ChoiceField("pwahl", "Rillensteigung", STEIGUNG, "auto"),
        NumberField("p", "Rillensteigung", "p", "mm", 16, min=1, decimals=1, visible_if={"pwahl": ["frei"]}),
        NumberField("wS", "Sicherheitswindungen", "w_S", "", 2, min=2, max=10, min_inclusive=True, decimals=1,
                    tooltip="DIN 15020-1: mindestens 2 Windungen bleiben in tiefster Hakenstellung auf der Trommel"),
        NumberField("wB", "Befestigungswindungen (Seilklemmen)", "w_B", "", 2, min=0, max=10, min_inclusive=True,
                    decimals=1),
        NumberField("rand", "Randzuschlag je Trommelende", "l_R", "mm", 40, min=0, min_inclusive=True, decimals=0,
                    tooltip="Bordscheibe, Freiraum bis zum Trommelboden"),
        NumberField("mitte", "Mittelstück (Zwillingstrommel)", "l_M", "mm", 80, min=0, min_inclusive=True, decimals=0,
                    visible_if={"z": ["2"]}),
        ChoiceField("werkstoff", "Trommelwerkstoff", [(k, v[0]) for k, v in WERKSTOFF.items()] + [("frei", "frei")],
                    "s355"),
        NumberField("szul", "Zulässige Druckspannung", "σ_zul", "N/mm**2", 100, min=0, decimals=0,
                    visible_if={"werkstoff": ["frei"]}),
        NumberField("v", "Hubgeschwindigkeit", "v_H", "m/min", 8, min=0, decimals=1),
        NumberField("a", "Abstand Trommel – erste Seilrolle", "a", "m", 0, min=0, min_inclusive=True, decimals=2,
                    tooltip="Für die Schrägzugkontrolle; 0 = nicht prüfen"),
    ]

    def compute(self, inp) -> None:
        raw = {k: (v.magnitude if hasattr(v, "magnitude") else v) for k, v in inp.items()}
        for k, u in (("d", "mm"), ("D", "mm"), ("H", "m"), ("p", "mm"), ("rand", "mm"), ("mitte", "mm")):
            raw[k] = inp[k].to(u).magnitude
        d, D = raw["d"], raw["D"]
        S = inp["S"].to("N").magnitude
        n = int(round(float(raw["n"])))
        z = int(raw["z"])
        if n % z:
            raise ValueError("Bei der Zwillingstrommel muss die Zahl der tragenden Stränge gerade sein.")
        n_e = n // z
        t = _geometrie(raw)
        if t.p < d:
            raise ValueError(f"Rillensteigung p = {fmt_num(t.p, 1)} mm ist kleiner als der Seildurchmesser.")
        self.step("Aufzuwickelnde Seillänge je Seilende", "L_S = n_e·H", f"L_S = {n_e} · {fmt_num(raw['H'], 2)} m",
                  f"{fmt_num(t.L_S, 2)} m")
        self.step("Nutzwindungen", "w_N = L_S / (π·D)", f"w_N = {fmt_num(t.L_S * 1000, 0)} mm / (π·{fmt_num(D, 0)} mm)",
                  fmt_num(t.w_N, 2))
        self.step("Windungen je Seilende", "w = ⌈w_N + w_S + w_B⌉",
                  f"w = ⌈{fmt_num(t.w_N, 2)} + {fmt_num(float(raw['wS']), 1)} + {fmt_num(float(raw['wB']), 1)}⌉",
                  f"{t.w}")
        self.step("Rillensteigung", "p ≈ 1,1·d (aufgerundet auf 0,5 mm)" if raw["pwahl"] == "auto" else "vorgegeben",
                  f"d = {fmt_num(d, 1)} mm", f"p = {fmt_num(t.p, 1)} mm")
        self.step("Rillenlänge je Seilende", "l_W = w·p", f"l_W = {t.w} · {fmt_num(t.p, 1)} mm",
                  f"{fmt_num(t.l_W, 0)} mm")
        formel = "L = 2·l_W + l_M + 2·l_R" if z == 2 else "L = l_W + 2·l_R"
        self.step("Trommellänge", formel, f"l_R = {fmt_num(raw['rand'], 0)} mm"
                  + (f", l_M = {fmt_num(raw['mitte'], 0)} mm" if z == 2 else ""), f"{fmt_num(t.L, 0)} mm")

        szul = float(raw["szul"]) if raw["werkstoff"] == "frei" else WERKSTOFF[raw["werkstoff"]][1]
        s_erf = S / (t.p * szul) if szul > 0 else math.inf
        self.step("Wanddicke unter Rillengrund (Ringdruck)", "s_erf = S / (p·σ_zul)",
                  f"s_erf = {fmt_num(S, 0)} N / ({fmt_num(t.p, 1)} mm · {fmt_num(szul, 0)} N/mm²)",
                  f"{fmt_num(s_erf, 1)} mm")
        D_rg = D - d
        D_i = D_rg - 2 * s_erf
        M = S * D / 2 / 1000 * z
        v = inp["v"].to("m/min").magnitude
        n_T = v * n_e / (math.pi * D / 1000)
        P = M * 2 * math.pi * n_T / 60
        self.step("Trommelmoment", "M_T = z·S·D/2", f"M_T = {z} · {fmt_num(S / 1000, 2)} kN · {fmt_num(D, 0)} mm / 2",
                  f"{fmt_num(M / 1000, 3)} kN·m")
        self.step("Trommeldrehzahl", "n_T = v_H·n_e / (π·D)",
                  f"n_T = {fmt_num(v, 1)} m/min · {n_e} / (π · {fmt_num(D / 1000, 3)} m)", f"{fmt_num(n_T, 2)} 1/min")

        self.result("LS", "Seillänge je Seilende auf der Trommel", "L_S", Q_(t.L_S, "m"), "m", 2)
        self.result("wN", "Nutzwindungen je Seilende", "w_N", Q_(t.w_N, ""), "", 2)
        self.result("w", "Windungen je Seilende (gesamt)", "w", Q_(t.w, ""), "", 0, highlight=True)
        self.result("p", "Rillensteigung", "p", Q_(t.p, "mm"), "mm", 1, highlight=True)
        self.result("r", "Rillenradius", "r", Q_(sl.RILLENRADIUS * d, "mm"), "mm", 1)
        self.result("lW", "Rillenlänge je Seilende", "l_W", Q_(t.l_W, "mm"), "mm", 0)
        self.result("L", "Trommellänge", "L", Q_(t.L, "mm"), "mm", 0, highlight=True)
        self.result("Drg", "Durchmesser Rillengrund", "D_RG", Q_(D_rg, "mm"), "mm", 0)
        self.result("s", "Mindestwanddicke (Ringdruck)", "s_erf", Q_(s_erf, "mm"), "mm", 1, highlight=True)
        self.result("Di", "Innendurchmesser bei s_erf", "D_i", Q_(D_i, "mm"), "mm", 0)
        self.result("M", "Trommelmoment", "M_T", Q_(M / 1000, "kN*m"), "kN*m", 3)
        self.result("nT", "Trommeldrehzahl", "n_T", Q_(n_T, "1/min"), "1/min", 2)
        self.result("P", "Leistung an der Trommel", "P_T", Q_(P / 1000, "kW"), "kW", 2)

        a = inp["a"].to("m").magnitude
        if a > 0:
            e = t.l_W / 2 / 1000
            beta = math.degrees(math.atan(e / a))
            self.step("Schrägzug zur ersten Seilrolle", "tan β = (l_W/2) / a (Seilrolle mittig über dem Rillenbereich)",
                      f"tan β = {fmt_num(e, 3)} m / {fmt_num(a, 2)} m", f"β = {fmt_num(beta, 2)}°")
            self.result("beta", "Schrägzugwinkel", "β", Q_(beta, "degree"), "degree", 2, highlight=True)
            a_min = e / math.tan(math.radians(sl.SCHRAEGZUG_MAX))
            if beta > sl.SCHRAEGZUG_MAX:
                self.warn(f"Schrägzug {fmt_num(beta, 1)}° > 4° – Abstand zur Seilrolle auf mindestens "
                          f"{fmt_num(a_min, 2)} m vergrößern oder Trommel kürzer/größer ausführen.")
            else:
                self.info(f"Schrägzug ≤ 4° eingehalten (Mindestabstand {fmt_num(a_min, 2)} m).")
        if t.p > 1.25 * d:
            self.warn("Rillensteigung deutlich größer als üblich (p ≈ 1,08 … 1,15·d) – Trommel wird unnötig lang.")
        if D_i <= 0:
            self.warn("Wanddicke größer als der Trommelradius – Durchmesser vergrößern.")
        if t.L > 5 * D:
            self.info("Lange Trommel (L > 5·D): Durchbiegung und Biegespannung der Trommel gesondert nachweisen.")
        self.info("Wanddicke aus dem Ringdruck des aufgewickelten Seils (dünnwandiger Ring, ohne Abminderung durch "
                  "die elastische Seilentlastung – konservativ). Biegung, Torsion, Beulen, Bordscheiben, Seil"
                  "befestigung und Schweißnähte gesondert nachweisen. Nur einlagige Wicklung.")

    def sketch_svg(self, raw) -> str:
        s = Svg(360, 240)
        try:
            t = _geometrie(raw)
            z = int(raw["z"])
            d, D = float(raw["d"]), float(raw["D"])
            szul = float(raw["szul"]) if raw["werkstoff"] == "frei" else WERKSTOFF[raw["werkstoff"]][1]
            s_erf = float(raw["S"]) * 1000 / (t.p * szul)
            lab = {"L": f"L = {fmt_num(t.L, 0)} mm", "lW": f"l = {fmt_num(t.l_W, 0)} mm", "D": f"D = {fmt_num(D, 0)}",
                   "d": f"d = {fmt_num(d, 1)}", "p": f"p = {fmt_num(t.p, 1)}",
                   "w": f"{t.w} Windungen je Seilende", "s": f"s ≥ {fmt_num(s_erf, 1)}"}
        except Exception:  # noqa: BLE001
            z = 1
            lab = {"L": "L", "lW": "l", "D": "D", "d": "d", "p": "p", "w": "Windungen", "s": "s"}
        x0, x1, yt, yb = 70, 300, 70, 160          # Trommelmantel
        s.rect(x0 - 8, yt - 14, 8, yb - yt + 28, fill="#c9d6e3")          # Bordscheiben
        s.rect(x1, yt - 14, 8, yb - yt + 28, fill="#c9d6e3")
        s.rect(x0, yt, x1 - x0, yb - yt, fill="#dce6f1")
        s.line(x0 - 30, (yt + yb) / 2, x1 + 30, (yt + yb) / 2, MUTED, 1, "6,3")   # Achse
        # Rillen (Windungen) – je Seilende ein Rillenbereich
        bereiche = [(x0 + 10, x1 - 10)] if z == 1 else [(x0 + 10, (x0 + x1) / 2 - 14), ((x0 + x1) / 2 + 14, x1 - 10)]
        for a, b in bereiche:
            xx = a
            while xx < b:
                s.line(xx, yt, xx + 8, yb, "#8fa3b8", 1)
                xx += 10
        # ablaufendes Seil
        for i, (a, b) in enumerate(bereiche):
            xs = b - 6 if (z == 1 or i == 1) else a + 6
            s.line(xs, yb, xs, 205, ACCENT, 2.4)
        s.text(bereiche[-1][1] - 6, 222, "S", 13, ACCENT, bold=True)
        # Bemaßungen
        s.dim_h(x0, x1, 30, lab["L"])
        a, b = bereiche[0]
        s.dim_h(a, b, 52, lab["lW"])
        s.dim_v(36, yt, yb, lab["D"], side="left")
        # Detail Rille: Steigung p und Seil d
        cx, cy = 96, 196
        for k in range(3):
            s.circle(cx + k * 18, cy, 7, fill="#f5d7d3")
        s.dim_h(cx, cx + 18, 226, lab["p"])
        s.text(cx + 48, cy + 4, lab["d"], 11, INK, "start")
        s.text(8, 14, lab["w"], 11, MUTED, "start")
        # Wanddicke: Bohrung gestrichelt, Maß rechts neben der Bordscheibe
        s.line(x0, yt + 9, x1, yt + 9, MUTED, 1, "4,3").line(x0, yb - 9, x1, yb - 9, MUTED, 1, "4,3")
        s.text(352, 14, lab["s"] + (" mm Wand" if lab["s"] != "s" else ""), 11, MUTED, "end")
        return s.render()
