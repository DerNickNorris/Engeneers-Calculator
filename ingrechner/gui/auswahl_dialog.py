"""Auswahltabelle für zwei Auswahlfelder (z. B. Lastkollektiv × Laufzeitklasse → Triebwerkgruppe)."""

from __future__ import annotations

from html import escape

from PySide6.QtCore import Qt
from PySide6.QtGui import QBrush, QColor
from PySide6.QtWidgets import (
    QAbstractItemView,
    QDialog,
    QDialogButtonBox,
    QHeaderView,
    QLabel,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
)

from ingrechner.core.model import Calculator, ChoiceField, MatrixAuswahl

from .theme import C


class MatrixAuswahlDialog(QDialog):
    def __init__(self, calc: Calculator, zeile: str, spalte: str, parent=None) -> None:
        super().__init__(parent)
        spec: MatrixAuswahl = calc.auswahl_tabelle  # type: ignore[assignment]
        self.spec = spec
        fz: ChoiceField = calc.field(spec.zeilen_feld)    # type: ignore[assignment]
        fs: ChoiceField = calc.field(spec.spalten_feld)   # type: ignore[assignment]
        self.zeilen = [v for v, _ in fz.options]
        self.spalten = [v for v, _ in fs.options]
        self.setWindowTitle(spec.titel)
        self.resize(1100, 420)

        lay = QVBoxLayout(self)
        kopf = QLabel(f"<b>{fz.label}</b> (Zeilen) × <b>{fs.label}</b> (Spalten) → {spec.ergebnis}. "
                      "Zelle anklicken und „Übernehmen“ (oder doppelklicken).")
        kopf.setWordWrap(True)
        lay.addWidget(kopf)

        t = QTableWidget(len(self.zeilen), len(self.spalten))
        t.setEditTriggers(QAbstractItemView.NoEditTriggers)
        t.setSelectionMode(QAbstractItemView.SingleSelection)
        t.setSelectionBehavior(QAbstractItemView.SelectItems)
        t.setHorizontalHeaderLabels([f"{v}\n{spec.spalten_info[v]}" if v in spec.spalten_info else lbl
                                     for v, lbl in fs.options])
        t.setVerticalHeaderLabels([lbl for _, lbl in fz.options])
        for i, (v, lbl) in enumerate(fz.options):
            info = spec.zeilen_info.get(v, "")
            if info:
                t.verticalHeaderItem(i).setToolTip(info)
        for i, z in enumerate(self.zeilen):
            for j, s in enumerate(self.spalten):
                it = QTableWidgetItem(spec.zellen.get((z, s), "–"))
                it.setTextAlignment(Qt.AlignCenter)
                it.setToolTip(f"{fz.label_for(z)} · {fs.label_for(s)} → {it.text()}")
                t.setItem(i, j, it)
        t.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        t.verticalHeader().setSectionResizeMode(QHeaderView.ResizeToContents)
        t.resizeRowsToContents()
        hoehe = t.horizontalHeader().sizeHint().height() + sum(t.rowHeight(i) for i in range(t.rowCount()))
        t.setFixedHeight(hoehe + 2 * t.frameWidth() + 2)
        t.currentCellChanged.connect(self._aktualisieren)
        t.cellDoubleClicked.connect(lambda *_: self.accept())
        self.table = t
        lay.addWidget(t)

        if spec.zeilen_info:
            erl = "<br>".join(f"<b>{escape(fz.label_for(v))}:</b> {escape(spec.zeilen_info[v])}"
                              for v in self.zeilen if v in spec.zeilen_info)
            lbl = QLabel(erl)
            lbl.setWordWrap(True)
            lbl.setTextFormat(Qt.RichText)
            lay.addWidget(lbl)
        if spec.hinweis:
            h = QLabel(spec.hinweis)
            h.setWordWrap(True)
            h.setStyleSheet(f"color:{C['muted']};")
            lay.addWidget(h)

        self.auswahl_label = QLabel()
        self.auswahl_label.setStyleSheet("font-weight: 600;")
        lay.addWidget(self.auswahl_label)

        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.button(QDialogButtonBox.Ok).setText("Übernehmen")
        bb.button(QDialogButtonBox.Cancel).setText("Abbrechen")
        bb.accepted.connect(self.accept)
        bb.rejected.connect(self.reject)
        lay.addWidget(bb)

        i = self.zeilen.index(zeile) if zeile in self.zeilen else 0
        j = self.spalten.index(spalte) if spalte in self.spalten else 0
        t.setCurrentCell(i, j)
        self._aktualisieren(i, j)

    def _aktualisieren(self, i: int, j: int, *_args) -> None:
        if i < 0 or j < 0:
            return
        for r in range(self.table.rowCount()):
            for c in range(self.table.columnCount()):
                it = self.table.item(r, c)
                markiert = r == i or c == j
                it.setBackground(QBrush(QColor(C["accent_softer"])) if markiert else QBrush())
        txt = self.table.item(i, j).text()
        self.auswahl_label.setText(f"Auswahl: {self.table.verticalHeaderItem(i).text()} · "
                                   f"{self.table.horizontalHeaderItem(j).text().splitlines()[0]} → "
                                   f"{self.spec.ergebnis} {txt}")

    def auswahl(self) -> tuple[str, str]:
        return self.zeilen[self.table.currentRow()], self.spalten[self.table.currentColumn()]
