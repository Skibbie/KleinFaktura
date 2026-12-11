"""Export für Buchhaltung / Steuerberater, GoBD-Datenexport und Integritätsprüfung.
Datensicherung und Rücksicherung stehen in den Einstellungen (siehe backup_panel)."""
from __future__ import annotations

from datetime import date
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QApplication, QComboBox, QFileDialog, QGroupBox, QLabel, QMessageBox, QVBoxLayout, QWidget)

from app import config
from app.services import audit, documents, export
from app.ui.common import Ctx, button, error, hbox, open_file, page_title


class ExportPage(QWidget):
    def __init__(self, ctx: Ctx):
        super().__init__()
        self.ctx = ctx
        lay = QVBoxLayout(self)
        lay.addWidget(page_title("Export"))

        g1 = QGroupBox("Export für Buchhaltung / Steuerberater")
        l1 = QVBoxLayout(g1)
        self.year = QComboBox()
        for y in range(date.today().year, date.today().year - 11, -1):
            self.year.addItem(str(y), y)
        self.year.addItem("Alle Jahre", None)
        l1.addLayout(hbox(QLabel("Jahr:"), self.year, None))
        l1.addLayout(hbox(button("Umsatzliste + Einnahmen (Excel)", lambda: self.revenue("xlsx")),
                          button("Umsatzliste (CSV)", lambda: self.revenue("csv")),
                          button("DATEV-Buchungsstapel (Zahlungseingänge)", self.datev), None))
        l1.addWidget(QLabel("<span style='color:#5A6A6E'>DATEV-Konten unter Einstellungen → Steuer und Belege (Standard "
                            "SKR03: Bank 1200 an 8192 Steuerfreie Erlöse Kleinunternehmer). Bitte mit dem Steuerberater "
                            "abstimmen.</span>"))
        lay.addWidget(g1)

        g2 = QGroupBox("GoBD")
        l2 = QVBoxLayout(g2)
        l2.addLayout(hbox(button("Integrität prüfen (Protokoll + Archiv)", self.verify),
                          button("Datenexport für Betriebsprüfung (ZIP)", self.gobd),
                          button("Verfahrensdokumentation öffnen", self.procdoc), None))
        lay.addWidget(g2)

        lay.addStretch(1)

    def _ask_path(self, title, default, filt):
        path, _ = QFileDialog.getSaveFileName(self, title, str(Path.home() / "Documents" / default), filt)
        return Path(path) if path else None

    def revenue(self, fmt):
        y = self.year.currentData()
        p = self._ask_path("Umsatzliste speichern", f"Umsatzliste-{y or 'alle'}.{fmt}",
                           "Excel (*.xlsx)" if fmt == "xlsx" else "CSV (*.csv)")
        if p:
            try:
                export.export_revenue(self.ctx.con, p, y)
                open_file(p)
            except Exception as e:  # noqa: BLE001
                error(self, "Export", e)

    def datev(self):
        y = self.year.currentData() or date.today().year
        p = self._ask_path("DATEV-Export speichern", f"EXTF_Buchungsstapel_{y}.csv", "CSV (*.csv)")
        if p:
            try:
                export.export_datev(self.ctx.con, p, y)
                QMessageBox.information(self, "DATEV", f"Gespeichert:\n{p}")
            except Exception as e:  # noqa: BLE001
                error(self, "Export", e)

    def gobd(self):
        p = self._ask_path("GoBD-Export speichern", f"GoBD-Export-{date.today():%Y%m%d}.zip", "ZIP (*.zip)")
        if p:
            try:
                export.export_gobd(self.ctx.con, p)
                QMessageBox.information(self, "GoBD-Export", f"Gespeichert:\n{p}")
            except Exception as e:  # noqa: BLE001
                error(self, "Export", e)

    def verify(self):
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            ok, msg = audit.verify(self.ctx.con)
            problems = documents.verify_archive(self.ctx.con)
            mismatches = documents.verify_against_log(self.ctx.con)
            db_state = self.ctx.con.execute("PRAGMA integrity_check").fetchone()[0]
        except Exception as e:  # noqa: BLE001
            QApplication.restoreOverrideCursor()
            error(self, "Integritätsprüfung", e)
            return
        QApplication.restoreOverrideCursor()
        text = ("✓ " if ok else "✗ ") + msg + "\n"
        text += "✓ Alle Archivdateien vorhanden und unverändert." if not problems else "✗ Archiv:\n" + "\n".join(problems)
        text += ("\n✓ Belege stimmen mit dem Protokoll überein." if not mismatches
                 else "\n✗ Belege und Protokoll:\n" + "\n".join(mismatches))
        text += "\n✓ Datenbankdatei ist fehlerfrei." if db_state == "ok" else f"\n✗ Datenbankdatei: {db_state}"
        clean = ok and not problems and not mismatches and db_state == "ok"
        (QMessageBox.information if clean else QMessageBox.warning)(self, "Integritätsprüfung", text)

    def procdoc(self):
        open_file(config.BASE_DIR / "docs" / "Verfahrensdokumentation.md")
