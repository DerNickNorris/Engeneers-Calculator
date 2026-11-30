"""Seiltriebe nach DIN 15020-1: Tabellen, Seilzugkraft, Seil- und Rollendurchmesser, Seiltrommel, Kette."""

import math

import pytest

from ingrechner.calculators.maschinenbau import _seil as sl
from ingrechner.calculators.maschinenbau.seiltrieb import Seiltrieb
from ingrechner.calculators.maschinenbau.seiltrommel import Seiltrommel
from ingrechner.calculators.maschinenbau.seilzugkraft import Seilzugkraft
from ingrechner.core import links as lk
from ingrechner.core.model import Level
from ingrechner.core.project import Project
from ingrechner.core.registry import by_id

approx = pytest.approx


class TestTabellen:
    def test_triebwerkgruppen_monoton(self):
        for lk_ in ("L1", "L2", "L3", "L4"):
            idx = [sl.GRUPPEN.index(sl.gruppe(lk_, lz)) for lz, *_ in sl.LAUFZEIT]
            assert idx == sorted(idx)
        for lz, *_ in sl.LAUFZEIT:     # schwereres Kollektiv -> gleiche oder höhere Gruppe
            idx = [sl.GRUPPEN.index(sl.gruppe(k, lz)) for k in ("L1", "L2", "L3", "L4")]
            assert idx == sorted(idx)
        assert sl.gruppe("L2", "V1") == "1Am"
        assert sl.gruppe("L4", "V5") == "5m"

    def test_literaturwerte(self):
        # in der Literatur (Verreet, Beispielrechnung DIN 15020) bestätigte Einzelwerte
        assert sl.beiwert_c("5m", 1570, False)[0] == 0.132
        assert sl.beiwert_c("5m", 1570, True)[0] == 0.150
        assert sl.beiwert_c("4m", 1960, False) == (0.118, 1570)       # 3m … 5m: c für 1570 N/mm²
        assert sl.beiwert_h1("4m", False)[:2] == (22.4, 25)
        assert sl.beiwert_h2(7) == 1.12

    def test_beiwerte_plausibel(self):
        for g in sl.GRUPPEN:
            for drehfrei in (False, True):
                cs = [sl.beiwert_c(g, r, drehfrei)[0] for r in sl.FESTIGKEITEN]
                assert cs == sorted(cs, reverse=True)                 # höhere Festigkeit -> kleineres c
                assert sl.beiwert_c(g, 1570, True)[0] > sl.beiwert_c(g, 1570, False)[0]
                t, r, a = sl.beiwert_h1(g, drehfrei)
                assert a <= t < r
        c = [sl.beiwert_c(g, 1570, False)[0] for g in sl.GRUPPEN]
        assert c == sorted(c)

    def test_biegewechsel_h2(self):
        assert sl.biegewechsel(0, 0) == 1
        assert sl.biegewechsel(3, 0) == 7
        assert sl.biegewechsel(1, 1) == 7
        assert [sl.beiwert_h2(w) for w in (1, 5, 6, 9, 10, 20)] == [1, 1, 1.12, 1.12, 1.25, 1.25]

    def test_gefahrgut(self):
        assert sl.gefahrgut_gruppe("1Em") == "2m"
        assert sl.gefahrgut_gruppe("2m") == "3m"
        assert sl.gefahrgut_gruppe("5m") == "5m"

    def test_normreihen(self):
        assert sl.naechster(sl.SEIL_NENN, 9.12) == 10
        assert sl.naechster(sl.SEIL_NENN, 16) == 16
        assert sl.naechster(sl.ROLLEN_NENN, 161) == 180

    def test_flaschenzug(self):
        assert sl.flaschenzug_wirkungsgrad(1, 0.98) == 1
        assert sl.flaschenzug_wirkungsgrad(4, 0.98) == approx((1 - 0.98**4) / (4 * 0.02))


class TestSeilzugkraft:
    def test_standard(self):
        r = Seilzugkraft().run({})
        F = 5150 * 9.81
        eta = (1 - 0.98**4) / (4 * 0.02)
        assert r.value("S") == approx(F / (4 * eta) / 1000)

    def test_zwilling_und_leitrollen(self):
        r = Seilzugkraft().run({"n": 8, "z": "2", "k": 1, "lager": "gleit"})
        F = 5150 * 9.81
        eta = (1 - 0.96**4) / (4 * 0.04)
        assert r.value("S") == approx(F / (2 * 4 * eta * 0.96) / 1000)

    def test_zwilling_ungerade(self):
        r = Seilzugkraft().run({"n": 3, "z": "2"})
        assert any(m.level is Level.FEHLER for m in r.messages)


class TestSeiltrieb:
    def test_verreet_beispiel_gruppe_4m(self):
        # Triebwerkgruppe 4m (L3 × V4), nicht drehungsfrei, 1960 N/mm², w = 7 -> c = 0,118; h1 22,4 / 25; h2 1,12
        r = Seiltrieb().run({"S": 30, "lk": "L3", "lz": "V3", "fest": "1960", "ngl": 3, "nge": 0})
        assert r.ok
        d_min = 0.118 * math.sqrt(30000)
        assert r.value("dmin") == approx(d_min)
        assert r.value("d") == 22
        assert r.value("DTmin") == approx(22.4 * 22)
        assert r.value("DRmin") == approx(25 * 1.12 * 22)
        assert r.value("DAmin") == approx(16 * 22)
        assert r.value("DT") == 500 and r.value("DR") == 630 and r.value("DA") == 355
        assert any("1570" in m.text for m in r.messages)

    def test_standard(self):
        r = Seiltrieb().run({})
        assert r.value("c") == 0.08
        assert r.value("dmin") == approx(0.08 * math.sqrt(13000))
        assert r.value("d") == 10

    def test_gefahrgut_und_drehungsfrei(self):
        r = Seiltrieb().run({"gefahr": "ja", "art": "drehungsfrei"})
        assert r.value("c") == sl.beiwert_c("2m", 1770, True)[0]       # 1Am -> 2m

    def test_vorgegebener_durchmesser(self):
        r = Seiltrieb().run({"dwahl": "frei", "d": 8})
        assert any(m.level is Level.WARNUNG and "nicht zulässig" in m.text for m in r.messages)
        r = Seiltrieb().run({"dwahl": "frei", "d": 14})
        assert any(m.level is Level.WARNUNG and "25 %" in m.text for m in r.messages)

    def test_auswahltabelle(self):
        tab = Seiltrieb.auswahl_tabelle
        assert len(tab.zellen) == 4 * 9
        assert tab.zellen[("L2", "V1")] == "1Am"
        calc = Seiltrieb()
        assert calc.field(tab.zeilen_feld) and calc.field(tab.spalten_feld)

    def test_skizze_und_diagramm(self):
        from matplotlib.figure import Figure

        calc = Seiltrieb()
        raw = calc.defaults()
        svg = calc.sketch_svg(raw)
        assert "160 mm" in svg and "1Am" in svg
        assert calc.plot(Figure(), raw, calc.run(raw))


class TestSeiltrommel:
    def test_geometrie(self):
        r = Seiltrommel().run({"d": 16, "D": 400, "H": 12, "n": 4, "z": "1", "wS": 2, "wB": 2, "rand": 40})
        L_S = 48
        w_N = L_S * 1000 / (math.pi * 400)
        w = math.ceil(w_N + 4)
        p = 18.0                                     # 1,1·16 = 17,6 -> 18
        assert r.value("LS") == approx(L_S)
        assert r.value("w") == w
        assert r.value("p") == p
        assert r.value("L") == approx(w * p + 80)
        assert r.value("s") == approx(13000 / (p * 140))
        assert r.value("M") == approx(13 * 0.2)
        assert r.value("nT") == approx(8 * 4 / (math.pi * 0.4))

    def test_zwilling(self):
        r = Seiltrommel().run({"n": 4, "z": "2", "mitte": 100, "rand": 30})
        w = r.value("w")
        assert r.value("LS") == approx(20)
        assert r.value("L") == approx(2 * w * r.value("p") + 100 + 60)
        assert r.value("M") == approx(2 * 13 * 0.315 / 2)

    def test_schraegzug(self):
        r = Seiltrommel().run({"a": 1.0})
        assert r.value("beta") > 4
        assert any(m.level is Level.WARNUNG and "Schrägzug" in m.text for m in r.messages)
        r = Seiltrommel().run({"a": 10.0})
        assert r.value("beta") == approx(math.degrees(math.atan(r.value("lW") / 2000 / 10)))

    def test_skizze_mit_werten(self):
        calc = Seiltrommel()
        svg = calc.sketch_svg(calc.defaults())
        r = calc.run({})
        assert f"{int(round(r.value('L')))} mm" in svg.replace(" ", " ").replace(".", "")


def test_kette_seiltrieb():
    idx = next(i for i, k in enumerate(lk.KETTEN) if k.titel.startswith("Seiltrieb"))
    p = Project()
    ids = lk.kette_anlegen(p, lk.KETTEN[idx])
    res = lk.aufloesen(p, by_id())
    assert not res.fehler and all(res.results[i].ok for i in ids)
    assert res.inputs[ids[1]]["S"] == approx(res.results[ids[0]].value("S"), rel=1e-3)
    assert res.inputs[ids[2]]["d"] == res.results[ids[1]].value("d")
    assert res.inputs[ids[2]]["D"] == res.results[ids[1]].value("DT")
