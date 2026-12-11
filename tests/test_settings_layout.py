"""Aufteilung: DATEV unter „Steuer und Belege“, Datensicherung komplett in den Einstellungen, Seite „Export“."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from test_gui import gui  # noqa: E402,F401  (Fixture)


def _tab_of(sp, widget) -> str:
    w = widget
    while w is not None:
        for i in range(sp.tabs.count()):
            if sp.tabs.widget(i) is w:
                return sp.tabs.tabText(i)
        w = w.parentWidget()
    return ""


def test_datev_in_tax_tab_and_updates_tab_title(gui):
    app, ctx, log, mp, tmp = gui
    from app.ui.settings_page import SettingsPage
    sp = SettingsPage(ctx)
    assert _tab_of(sp, sp.chart) == "Steuer und Belege"
    assert _tab_of(sp, sp.edits["datev.konto_erloes"]) == "Steuer und Belege"
    assert sp.tabs.tabText(sp.updates_tab) == "Programm-Updates"               # Profil ohne Hottgenroth
    sp.profile.setCurrentIndex(sp.profile.findData("energieberatung"))
    assert sp.tabs.tabText(sp.updates_tab) == "Schnittstellen und Updates"
    assert _tab_of(sp, sp.backup_panel) == "Datensicherung"


def test_backup_waits_for_saved_settings(gui):
    app, ctx, log, mp, tmp = gui
    from app.db.database import set_setting
    from app.services import backup
    from app.ui.settings_page import SettingsPage
    set_setting(ctx.con, "backup.dir", str(tmp / "alt"))
    restarts = []
    sp = SettingsPage(ctx, restarts.append)
    sp.edits["backup.dir"].setText(str(tmp / "neu"))                         # noch nicht gespeichert
    sp.backup_panel.do_backup()
    sp.backup_panel.restore()
    assert sum("zuerst „Speichern“" in str(t) for n, t in log if n == "information") == 2
    assert not backup.list_backups(ctx.con) and not (tmp / "neu").exists() and not restarts
    assert sp.save(quiet=True)
    sp.backup_panel.do_backup()                                                # gespeichert: sichert in den neuen Ordner
    assert backup.list_backups(ctx.con) and backup.list_backups(ctx.con)[0].parent == tmp / "neu"
    assert sp.backup_panel.backups.item(0).text() == backup.list_backups(ctx.con)[0].name


def test_menu_has_export_page_without_backup(gui):
    app, ctx, log, mp, tmp = gui
    from app.ui import main_window
    from app.ui.export_page import ExportPage
    assert "Export" in main_window.PAGES and "Export & Sicherung" not in main_window.PAGES
    page = ExportPage(ctx)
    assert not hasattr(page, "do_backup") and not hasattr(page, "backups")


def test_save_per_tab_and_prompt_on_tab_change(gui):
    app, ctx, log, mp, tmp = gui
    from PySide6.QtWidgets import QPushButton
    from app.db.database import get_setting
    from app.ui import common, settings_page, texts_page
    from app.ui.main_window import PAGES
    answers = []
    for mod in (common, settings_page, texts_page):
        mp.setattr(mod, "ask_save", lambda *a, **k: answers.pop(0))
    sp = settings_page.SettingsPage(ctx)
    assert "Textbausteine" not in PAGES and sp.tabs.tabText(sp.texts_tab) == "Textbausteine"

    def save_buttons(i):
        return [b for b in sp.tabs.widget(i).findChildren(QPushButton) if b.text() == "Speichern"]
    titles = [sp.tabs.tabText(i) for i in range(sp.tabs.count())]
    for i, title in enumerate(titles):
        assert len(save_buttons(i)) == (0 if title == "Hinweise" else 1), title   # Textbausteine: im Editor
    assert not [b for b in sp.findChildren(QPushButton) if b.text() == "Einstellungen speichern"]

    firma, steuer = titles.index("Firma"), titles.index("Steuer und Belege")
    old = sp.edits["company.phone"].text()
    sp.edits["company.phone"].setText("0301234")
    answers.append(common.CANCEL)                                   # Abbrechen: bleibt im Reiter
    sp.tabs.setCurrentIndex(steuer)
    assert sp.tabs.currentIndex() == firma and sp.edits["company.phone"].text() == "0301234"
    answers.append(common.DISCARD)                                  # Verwerfen: alter Wert, Wechsel klappt
    sp.tabs.setCurrentIndex(steuer)
    assert sp.tabs.currentIndex() == steuer and sp.edits["company.phone"].text() == old
    sp.edits["ku.warn_percent"].setText("90")
    answers.append(common.SAVE)                                     # Speichern beim Wechsel
    sp.tabs.setCurrentIndex(firma)
    assert sp.tabs.currentIndex() == firma and get_setting(ctx.con, "ku.warn_percent") == "90"
    sp.tabs.setCurrentIndex(steuer)                                 # nichts geändert: keine Rückfrage
    assert sp.tabs.currentIndex() == steuer and not answers
    save_buttons(steuer)[0].click()                                 # Knopf im Reiter speichert
    assert any(t == "Gespeichert." for n, t in log if n == "information")

    # Textbausteine: Rückfrage kommt vom Editor, Abbrechen hält fest
    sp.tabs.setCurrentIndex(sp.texts_tab)
    sp.tb_tab.new()
    sp.tb_tab.title.setText("Neuer Baustein")
    sp.tb_tab.body.setPlainText("Text")
    answers.append(common.CANCEL)
    sp.tabs.setCurrentIndex(firma)
    assert sp.tabs.currentIndex() == sp.texts_tab
    answers.append(common.CANCEL)                                   # auch beim Verlassen der Einstellungen
    assert not sp.confirm_leave()
    answers.append(common.SAVE)
    sp.tabs.setCurrentIndex(firma)
    assert sp.tabs.currentIndex() == firma
    assert ctx.con.execute("SELECT COUNT(*) FROM textblock WHERE title='Neuer Baustein'").fetchone()[0] == 1
