"""Seiltrieb nach DIN 15020-1: Triebwerkgruppe, Seil-Nenndurchmesser, Durchmesser von Trommel und Rollen."""

from __future__ import annotations

import numpy as np

from ingrechner.core.model import Calculator, ChoiceField, MatrixAuswahl, NumberField
from ingrechner.core.svg import ACCENT, INK, MUTED, Svg
from ingrechner.core.units import Q_, fmt_num

from . import _seil as sl

ART = [("normal", "nicht drehungsfrei (Standardseil)"), ("drehungsfrei", "drehungsfrei / drehungsarm")]
FEST = [(str(r), f"{r} N/mm²") for r in sl.FESTIGKEITEN]
JA_NEIN = [("nein", "nein"), ("ja", "ja – feuerflüssige Massen, Gefahrgut")]
D_WAHL = [("auto", "nächster Normdurchmesser"), ("frei", "Seildurchmesser vorgeben")]

_ZELLEN = {(lk, lz): sl.gruppe(lk, lz) for lk, *_ in sl.LASTKOLLEKTIV for lz, *_ in sl.LAUFZEIT}


def _berechnen(raw) -> tuple[str, str, sl.Seiltrieb]:
    """Triebwerkgruppe (ermittelt, maßgebend) und Auslegung aus Rohwerten."""
    g0 = sl.gruppe(raw["lk"], raw["lz"])
    g = sl.gefahrgut_gruppe(g0) if raw["gefahr"] == "ja" else g0
    d_wahl = float(raw["d"]) if raw["dwahl"] == "frei" else None
    res = sl.auslegen(float(raw["S"]) * 1000, g, int(raw["fest"]), raw["art"] == "drehungsfrei",
                      int(round(float(raw["ngl"]))), int(round(float(raw["nge"]))), d_wahl)
    return g0, g, res


class Seiltrieb(Calculator):
    id = "mb.seiltrieb"
    title = "Seiltrieb – Seil- und Rollendurchmesser"
    category = "Maschinenbau"
    description = (
        "Auslegung von Seiltrieben in Hebezeugen nach DIN 15020-1: Triebwerkgruppe aus Lastkollektiv und "
        "Laufzeitklasse (Auswahltabelle), Mindest-Seildurchmesser d_min = c·√S mit Normdurchmesser sowie "
        "Mindestdurchmesser von Seiltrommel, Seilrollen (Umlenkrollen) und Ausgleichsrolle D = h₁·h₂·d mit "
        "Normdurchmessern (R20)."
    )
    norm = "d_min = c·√S;  D_min = h₁·h₂·d;  DIN 15020-1 Tab. 1, 2, 4, 5"
    keywords = ("seiltrieb", "seil", "seildurchmesser", "din 15020", "triebwerkgruppe", "lastkollektiv",
                "laufzeitklasse", "seiltrommel", "seilrolle", "umlenkrolle", "ausgleichsrolle", "ausgleichsscheibe",
                "hebezeug", "kran", "hubwerk", "drahtseil", "leitzug", "seilzug", "biegewechsel")
    disclaimer = Calculator.disclaimer + " " + sl.TABELLEN_STAND

    fields = [
        NumberField("S", "Größte Seilzugkraft", "S", "kN", 13, min=0, decimals=3,
                    tooltip="Aus dem Rechner „Seiltrieb – Seilzugkraft“ übernehmen (verknüpfen)"),
        ChoiceField("lk", "Lastkollektiv", [(k, n) for k, n, *_ in sl.LASTKOLLEKTIV], "L2",
                    tooltip="Über „Auswahltabelle öffnen …“ zusammen mit der Laufzeitklasse wählen"),
        ChoiceField("lz", "Laufzeitklasse", [(k, f"{k} ({t})") for k, t, _ in sl.LAUFZEIT], "V1",
                    tooltip="Mittlere Laufzeit je Tag, bezogen auf ein Jahr"),
        ChoiceField("gefahr", "Transport gefährlicher Güter", JA_NEIN, "nein",
                    tooltip="Triebwerkgruppe eine Stufe höher, mindestens 2m"),
        ChoiceField("art", "Seilart", ART, "normal"),
        ChoiceField("fest", "Nennfestigkeit der Drähte", FEST, "1770"),
        NumberField("ngl", "Seilrollen mit gleichsinniger Biegung", "n_gl", "", 1, min=0, max=20, min_inclusive=True,
                    decimals=0, tooltip="Im ungünstigsten Seilabschnitt durchlaufene Seilrollen (je 2 Biegewechsel)"),
        NumberField("nge", "Seilrollen mit Gegenbiegung", "n_geg", "", 0, min=0, max=20, min_inclusive=True,
                    decimals=0, tooltip="S-förmige Umlenkung, Biegung in Gegenrichtung (je 4 Biegewechsel)"),
        ChoiceField("dwahl", "Seil-Nenndurchmesser", D_WAHL, "auto"),
        NumberField("d", "Gewählter Seildurchmesser", "d", "mm", 12, min=2, max=120, decimals=1,
                    visible_if={"dwahl": ["frei"]}),
    ]

    auswahl_tabelle = MatrixAuswahl(
        titel="Triebwerkgruppe nach DIN 15020-1, Tabelle 1",
        zeilen_feld="lk",
        spalten_feld="lz",
        zellen=_ZELLEN,
        zeilen_info={k: f"{e} ({kk})" for k, _, e, kk in sl.LASTKOLLEKTIV},
        spalten_info={k: t for k, t, _ in sl.LAUFZEIT},
        hinweis=("Laufzeitklasse: mittlere tägliche Laufzeit des Triebwerks, auf ein Jahr bezogen. "
                 "k: kubischer Mittelwert der Lasten bezogen auf die größte Last. " + sl.TABELLEN_STAND),
        ergebnis="Triebwerkgruppe",
    )

    def compute(self, inp) -> None:
        raw = {k: (v.magnitude if hasattr(v, "magnitude") else v) for k, v in inp.items()}
        raw["S"] = inp["S"].to("kN").magnitude
        raw["d"] = inp["d"].to("mm").magnitude
        g0, g, r = _berechnen(raw)
        S = raw["S"] * 1000
        lk = dict((k, n) for k, n, *_ in sl.LASTKOLLEKTIV)[raw["lk"]]
        self.step("Triebwerkgruppe (Tabelle 1)", "Lastkollektiv × Laufzeitklasse",
                  f"{lk}, {raw['lz']}", g0)
        if g != g0:
            self.step("Gefährliche Güter", "eine Gruppe höher, mindestens 2m", g0, g)
        art = "drehungsfrei" if raw["art"] == "drehungsfrei" else "nicht drehungsfrei"
        sub_c = f"{g}, {art}, {r.R_c} N/mm²"
        self.step("Beiwert c (Tabelle 2)", "c = f(Triebwerkgruppe, Seilart, Festigkeit)", sub_c,
                  f"{fmt_num(r.c, 4)} mm/√N")
        self.step("Mindest-Seildurchmesser", "d_min = c·√S", f"d_min = {fmt_num(r.c, 4)} · √{fmt_num(S, 0)} N",
                  f"{fmt_num(r.d_min, 2)} mm")
        quelle = "vorgegeben" if raw["dwahl"] == "frei" else "nächster Normdurchmesser"
        self.step("Seil-Nenndurchmesser", "d ≥ d_min", quelle, f"d = {fmt_num(r.d, 1)} mm")
        self.step("Biegewechsel", "w = 1 (Trommel) + 2·n_gl + 4·n_geg",
                  f"w = 1 + 2·{int(raw['ngl'])} + 4·{int(raw['nge'])}", f"{r.w}")
        self.step("Beiwerte h₁ (Tabelle 4), h₂ (Tabelle 5)", "h₂ nur für Seilrollen; Trommel, Ausgleichsrolle h₂ = 1",
                  f"h₁ = {fmt_num(r.h1[0], 1)} / {fmt_num(r.h1[1], 1)} / {fmt_num(r.h1[2], 1)}",
                  f"h₂ = {fmt_num(r.h2, 2)}")
        namen = ("Seiltrommel", "Seilrolle (Umlenkrolle)", "Ausgleichsrolle")
        for name, h1, h2, Dm, Dn in zip(namen, r.h1, (1, r.h2, 1), r.D_min, r.D):
            self.step(f"Durchmesser {name}", "D_min = h₁·h₂·d",
                      f"D_min = {fmt_num(h1, 1)} · {fmt_num(h2, 2)} · {fmt_num(r.d, 1)} mm",
                      f"{fmt_num(Dm, 0)} mm" + (f" → Normdurchmesser {fmt_num(Dn, 0)} mm" if Dn else ""))

        self.result("c", "Beiwert c in mm/√N", "c", Q_(r.c, ""), "", 4)
        self.result("dmin", "Mindest-Seildurchmesser", "d_min", Q_(r.d_min, "mm"), "mm", 2)
        self.result("d", "Seil-Nenndurchmesser", "d", Q_(r.d, "mm"), "mm", 1, highlight=True)
        self.result("w", "Biegewechsel", "w", Q_(r.w, ""), "", 0)
        self.result("DTmin", "Mindestdurchmesser Seiltrommel", "D_T,min", Q_(r.D_min[0], "mm"), "mm", 0)
        if r.D[0]:
            self.result("DT", "Seiltrommel (Normdurchmesser)", "D_T", Q_(r.D[0], "mm"), "mm", 0, highlight=True)
        self.result("DRmin", "Mindestdurchmesser Seilrolle", "D_R,min", Q_(r.D_min[1], "mm"), "mm", 0)
        if r.D[1]:
            self.result("DR", "Seilrolle / Umlenkrolle (Normdurchmesser)", "D_R", Q_(r.D[1], "mm"), "mm", 0,
                        highlight=True)
        self.result("DAmin", "Mindestdurchmesser Ausgleichsrolle", "D_A,min", Q_(r.D_min[2], "mm"), "mm", 0)
        if r.D[2]:
            self.result("DA", "Ausgleichsrolle (Normdurchmesser)", "D_A", Q_(r.D[2], "mm"), "mm", 0, highlight=True)
        self.result("r", "Rillenradius", "r", Q_(sl.RILLENRADIUS * r.d, "mm"), "mm", 1)

        self.info(f"Triebwerkgruppe {g}" + (f" (ermittelt {g0}, erhöht wegen gefährlicher Güter)" if g != g0 else "")
                  + f"; Beiwert c = {fmt_num(r.c, 4)} mm/√N.")
        if r.R_c != int(raw["fest"]):
            self.info(f"In Triebwerkgruppe {g} ist c für {r.R_c} N/mm² anzusetzen – höhere Drahtfestigkeit "
                      "erlaubt, aber ohne kleineren Seildurchmesser.")
        if r.d < r.d_min - 1e-9:
            self.warn(f"Gewählter Seildurchmesser {fmt_num(r.d, 1)} mm < d_min = {fmt_num(r.d_min, 2)} mm – "
                      "nicht zulässig.")
        elif r.d > 1.25 * r.d_min:
            self.warn(f"Seildurchmesser mehr als 25 % über d_min ({fmt_num(1.25 * r.d_min, 1)} mm): Seil wird "
                      "schlecht ausgenutzt; Trommel und Rollen werden unnötig groß.")
        if any(x is None for x in r.D):
            self.warn("Durchmesser über der hinterlegten Normreihe – Wert nach Hersteller festlegen.")
        self.info("Durchmesser D jeweils auf Seilmitte bezogen. Ausgleichsrolle: Rolle ohne Seillauf "
                  "(nur Ausgleich), daher keine Biegewechsel. Schrägzug an Trommel und Rollen ≤ 4°.")
        self.info(sl.TABELLEN_STAND)

    def plot(self, fig, raw, result) -> bool:
        if not result.ok:
            return False
        S = float(raw["S"])
        drehfrei = raw["art"] == "drehungsfrei"
        fest = int(raw["fest"])
        xs = np.linspace(max(S * 0.1, 0.1), S * 2.5, 80)
        ax = fig.subplots()
        g_akt = _berechnen(raw)[1]
        for g in sl.GRUPPEN:
            c, _ = sl.beiwert_c(g, fest, drehfrei)
            fett = g == g_akt
            ax.plot(xs, c * np.sqrt(xs * 1000), lw=2.4 if fett else 1, color="#1f6fb2" if fett else "#b8c4d0")
            ax.text(xs[-1], c * np.sqrt(xs[-1] * 1000), f" {g}", fontsize=8, va="center",
                    color="#1f6fb2" if fett else "#6b7b8c")
        ax.plot([S], [result.value("dmin")], "o", color="#c0392b")
        ax.axhline(result.value("d"), color="#27ae60", ls="--", lw=1, label=f"gewählt d = {fmt_num(result.value('d'), 1)} mm")
        ax.set_xlabel("Seilzugkraft S  [kN]")
        ax.set_ylabel("Mindest-Seildurchmesser  [mm]")
        ax.set_title("Mindest-Seildurchmesser je Triebwerkgruppe")
        ax.grid(True, alpha=0.3)
        ax.legend(loc="upper left")
        return True

    def sketch_svg(self, raw) -> str:
        s = Svg(360, 240)
        try:
            _, g, r = _berechnen(raw)
            mm = [f"{fmt_num(x, 0)} mm" if x else "–" for x in r.D]
            lab = (f"Trommel {mm[0]}", f"Umlenkrolle {mm[1]}", f"Ausgleichsrolle {mm[2]}",
                   f"Seil d = {fmt_num(r.d, 1)} mm", f"Triebwerkgruppe {g}")
        except Exception:  # noqa: BLE001 - Skizze auch bei unvollständigen Eingaben
            lab = ("Seiltrommel", "Umlenkrolle", "Ausgleichsrolle", "Seil d", "")
        s.line(150, 40, 350, 40, INK, 3)                                       # Kranträger
        s.line(195, 40, 195, 52, INK, 1.6).line(310, 40, 310, 56, INK, 1.6)
        s.circle(195, 70, 18, fill="#eef3f8").circle(195, 70, 3, fill=INK)      # Umlenkrolle
        s.circle(310, 68, 12, fill="#f5e6c8").circle(310, 68, 3, fill=INK)      # Ausgleichsrolle
        s.circle(255, 170, 18, fill="#eef3f8").circle(255, 170, 3, fill=INK)    # Unterflasche
        s.circle(65, 120, 34, fill="#dce6f1").circle(65, 120, 4, fill=INK)      # Trommel
        # Seilverlauf: Trommel -> Umlenkrolle -> Unterflasche -> Ausgleichsrolle
        s.line(65, 86, 195, 52, ACCENT, 2)
        s.line(213, 70, 237, 170, ACCENT, 2)
        s.line(273, 170, 298, 68, ACCENT, 2)
        s.line(255, 188, 255, 204, INK, 1.6)
        s.rect(240, 204, 30, 20, fill="#f5d7d3")
        s.text(195, 24, lab[1], 11, INK, bold=True)
        s.text(352, 98, lab[2], 11, INK, "end", bold=True)
        s.text(65, 176, lab[0], 11, INK, bold=True)
        s.text(65, 194, lab[3], 11, ACCENT)
        s.text(10, 230, lab[4], 11, MUTED, "start")
        return s.render()
