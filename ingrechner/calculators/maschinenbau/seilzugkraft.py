"""Seilzugkraft im Flaschenzug: größte Seilzugkraft S für die Seiltriebauslegung nach DIN 15020-1."""

from __future__ import annotations

from ingrechner.core.model import Calculator, ChoiceField, NumberField
from ingrechner.core.svg import ACCENT, INK, MUTED, Svg
from ingrechner.core.units import Q_, fmt_num

from ._seil import flaschenzug_wirkungsgrad

G = 9.81
LAGER = [("waelz", "Wälzlager (η = 0,98 je Rolle)"), ("gleit", "Gleitlager (η = 0,96 je Rolle)"),
         ("frei", "Wirkungsgrad frei")]
ETA_R = {"waelz": 0.98, "gleit": 0.96}
SEILENDEN = [("1", "einfach (1 Seilende)"), ("2", "Zwilling (2 Seilenden)")]


class Seilzugkraft(Calculator):
    id = "mb.seilzugkraft"
    title = "Seiltrieb – Seilzugkraft"
    category = "Maschinenbau"
    description = (
        "Größte Seilzugkraft S am auflaufenden Seil eines Hubwerks aus Nutzlast, Masse von Lastaufnahmemittel "
        "und Unterflasche, Einscherung (tragende Stränge), Zahl der Seilenden an der Trommel und den "
        "Rollenwirkungsgraden (Flaschenzug und feste Leitrollen). Grundlage für die Seilauswahl nach DIN 15020-1."
    )
    norm = "S = (m_L + m_A)·g / (z · n_e · η_F · η_R^k);  η_F = (1 − η_R^n_e) / (n_e·(1 − η_R));  DIN 15020-1"
    keywords = ("seilzugkraft", "seil", "flaschenzug", "einscherung", "hubwerk", "kran", "seiltrieb", "din 15020",
                "unterflasche", "rollenwirkungsgrad", "zwillingsflaschenzug", "hebezeug", "seilzug", "leitzug")

    fields = [
        NumberField("mL", "Nutzlast", "m_L", "kg", 5000, min=0, decimals=0),
        NumberField("mA", "Lastaufnahmemittel + Unterflasche", "m_A", "kg", 150, min=0, min_inclusive=True,
                    decimals=0, tooltip="Hakenflasche, Traverse, Greifer usw."),
        NumberField("n", "Tragende Seilstränge gesamt", "n", "", 4, min=1, max=24, min_inclusive=True, decimals=0,
                    tooltip="Anzahl der Seilstränge, an denen die Unterflasche hängt (Einscherung)"),
        ChoiceField("z", "Seilenden an der Trommel", SEILENDEN, "1"),
        ChoiceField("lager", "Lagerung der Seilrollen", LAGER, "waelz"),
        NumberField("etaR", "Wirkungsgrad je Seilrolle", "η_R", "", 0.97, min=0.8, max=1, decimals=3,
                    visible_if={"lager": ["frei"]}),
        NumberField("k", "Feste Leitrollen bis zur Trommel", "k", "", 0, min=0, max=10, min_inclusive=True,
                    decimals=0, tooltip="Umlenkrollen zwischen Flaschenzug und Trommel (je Seilende)"),
        NumberField("q", "Seilmasse je Meter", "q", "kg/m", 0, min=0, min_inclusive=True, decimals=2,
                    tooltip="Nur bei großer Hubhöhe nötig; 0 = Seileigengewicht vernachlässigen"),
        NumberField("H", "Hubhöhe", "H", "m", 10, min=0, min_inclusive=True, decimals=1),
    ]

    def compute(self, inp) -> None:
        mL = inp["mL"].to("kg").magnitude
        mA = inp["mA"].to("kg").magnitude
        n = int(round(float(inp["n"])))
        z = int(inp["z"])
        if n % z:
            raise ValueError("Beim Zwillingsflaschenzug muss die Zahl der tragenden Stränge gerade sein.")
        n_e = n // z
        eta_r = float(inp["etaR"]) if inp["lager"] == "frei" else ETA_R[inp["lager"]]
        k = int(round(float(inp["k"])))
        q = inp["q"].to("kg/m").magnitude
        H = inp["H"].to("m").magnitude
        m_seil = q * H * n
        F = (mL + mA + m_seil) * G
        eta_F = flaschenzug_wirkungsgrad(n_e, eta_r)
        eta_L = eta_r**k
        S = F / (z * n_e * eta_F * eta_L)
        self.step("Gewichtskraft", "F = (m_L + m_A + q·H·n)·g",
                  f"F = ({fmt_num(mL, 0)} + {fmt_num(mA, 0)} + {fmt_num(m_seil, 0)}) kg · 9,81 m/s²",
                  f"{fmt_num(F / 1000, 2)} kN")
        self.step("Stränge je Seilende", "n_e = n / z", f"n_e = {n} / {z}", f"{n_e}")
        self.step("Flaschenzugwirkungsgrad", "η_F = (1 − η_R^n_e) / (n_e·(1 − η_R))",
                  f"η_R = {fmt_num(eta_r, 3)}, n_e = {n_e}", fmt_num(eta_F, 4))
        self.step("Leitrollen", "η_L = η_R^k", f"k = {k}", fmt_num(eta_L, 4))
        self.step("Größte Seilzugkraft", "S = F / (z · n_e · η_F · η_L)",
                  f"S = {fmt_num(F / 1000, 2)} kN / ({z} · {n_e} · {fmt_num(eta_F, 4)} · {fmt_num(eta_L, 4)})",
                  f"{fmt_num(S / 1000, 3)} kN")
        self.result("F", "Gewichtskraft Last", "F", Q_(F / 1000, "kN"), "kN", 2)
        self.result("n_e", "Tragende Stränge je Seilende", "n_e", Q_(n_e, ""), "", 0)
        self.result("etaF", "Flaschenzugwirkungsgrad", "η_F", Q_(eta_F, ""), "", 4)
        self.result("eta", "Gesamtwirkungsgrad Seiltrieb", "η_ges", Q_(eta_F * eta_L, ""), "", 4)
        self.result("S", "Größte Seilzugkraft", "S", Q_(S / 1000, "kN"), "kN", 3, highlight=True)
        self.result("S0", "Seilzugkraft ohne Reibung", "S₀", Q_(F / (z * n_e) / 1000, "kN"), "kN", 3)
        self.info("DIN 15020-1: S ist die größte statische Seilzugkraft aus Nennlast, Lastaufnahmemittel und "
                  "Flaschenzugwirkungsgrad. Beschleunigungskräfte bleiben unberücksichtigt, solange sie klein sind "
                  "(übliche Hubwerke).")
        if q == 0 and H > 50:
            self.warn("Große Hubhöhe – Seileigengewicht (Seilmasse je Meter) berücksichtigen.")

    def sketch_svg(self, raw) -> str:
        s = Svg()
        try:
            n = max(1, int(round(float(raw.get("n", 4)))))
            z = int(raw.get("z", "1"))
        except (TypeError, ValueError):
            n, z = 4, 1
        n_e = max(1, n // z)
        top, unten = 40, 140
        x_a = 190
        breite = min(150, 26 * (n_e - 1))
        dx = breite / (n_e - 1) if n_e > 1 else 0
        xs = [x_a + i * dx for i in range(n_e)] if n_e > 1 else [x_a + breite / 2]
        s.line(x_a - 20, 16, x_a + breite + 20, 16, INK, 3)                  # Aufhängung
        s.rect(xs[0] - 16, unten, breite + 32, 20, fill="#eef3f8")
        # Stränge; abwechselnd oben (feste Rollen) und unten (Unterflasche) umgelenkt
        for i, x in enumerate(xs):
            s.line(x, top, x, unten, INK, 1.6)
            if i + 1 < len(xs):
                if i % 2 == 0:
                    s.circle((x + xs[i + 1]) / 2, unten + 2, dx / 2, fill="#ffffff")
                else:
                    s.circle((x + xs[i + 1]) / 2, top - 2, dx / 2, fill="#ffffff")
        if n_e % 2 == 0:
            s.line(xs[-1], top, xs[-1], 16, INK, 1.6)                        # Seilfestpunkt am Träger
        # Trommel links, Seil zum ersten Strang
        s.circle(70, 70, 28, fill="#dce6f1").circle(70, 70, 3, fill=INK)
        s.line(70, 42, xs[0], 42, ACCENT, 2.2).line(xs[0], 42, xs[0], top, ACCENT, 2.2)
        s.text(120, 36, "S", 13, ACCENT, bold=True)
        s.text(70, 116, "Trommel", 11, INK)
        mx = (xs[0] + xs[-1]) / 2
        s.line(mx, unten + 20, mx, unten + 36, INK, 1.6)
        s.rect(mx - 22, unten + 36, 44, 28, fill="#f5d7d3")
        s.text(mx, unten + 55, "m", 12, INK, italic=True)
        s.text(10, 160, f"n = {n} Stränge", 11, MUTED, "start")
        s.text(10, 176, f"{n_e} je Seilende", 11, MUTED, "start")
        if z == 2:
            s.text(10, 192, "Zwilling: 2 Seilenden", 11, MUTED, "start")
        return s.render()
