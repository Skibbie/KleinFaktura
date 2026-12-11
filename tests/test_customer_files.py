"""Issue 15: Dateien (PDFs, Fotos) zum Kunden."""
from __future__ import annotations

import sqlite3
import sys
import zipfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from test_core import _customer, con  # noqa: E402,F401  (Fixture)
from test_gui import gui  # noqa: E402,F401  (Fixture)


def _files(tmp_path):
    a = tmp_path / "Baustelle Süd.jpg"
    a.write_bytes(b"\xff\xd8\xff bild")
    b = tmp_path / "Angebot Fremdfirma.PDF"
    b.write_bytes(b"%PDF-1.4 skizze")
    return a, b


def test_add_list_open_remove(con, tmp_path):
    from app import config
    from app.services import audit, customer_files, documents
    cid = _customer(con)
    a, b = _files(tmp_path)
    bad = tmp_path / "rechnung.pdf.exe"
    bad.write_bytes(b"MZ")
    txt = tmp_path / "notiz.txt"
    txt.write_text("x")
    ids, problems = customer_files.add_files(con, cid, [a, b, bad, txt, tmp_path / "fehlt.pdf"])
    assert len(ids) == 2 and len(problems) == 3
    assert "Erlaubt sind PDF" in problems[0] and "Erlaubt sind PDF" in problems[1] and "nicht gefunden" in problems[2]
    rows = customer_files.list_files(con, cid)
    assert {r["name"] for r in rows} == {"Baustelle Süd.jpg", "Angebot Fremdfirma.PDF"}
    for r in rows:
        p = customer_files.file_path(r)
        assert p.parent == config.archive_dir() / "kunden" / str(cid) and p.read_bytes() in (a.read_bytes(), b.read_bytes())
        assert p.suffix in (".jpg", ".pdf")                              # Endung klein, Name ohne Sonderzeichen
    again, problems = customer_files.add_files(con, cid, [a])         # gleicher Inhalt: nicht doppelt
    assert again == [] and "schon vorhanden" in problems[0]
    other = _customer(con, last_name="Anders")
    assert customer_files.add_files(con, other, [a])[0]               # bei einem anderen Kunden schon
    with pytest.raises(ValueError):
        customer_files.add_files(con, 9999, [a])

    assert documents.verify_archive(con) == []
    stored = customer_files.file_path(rows[0])
    stored.chmod(0o666)
    stored.write_bytes(b"manipuliert")
    assert any("Kundendatei" in p and "verändert" in p for p in documents.verify_archive(con))

    customer_files.remove_file(con, rows[0]["id"])                    # schreibgeschützt abgelegt, trotzdem gelöscht
    assert not stored.exists() and len(customer_files.list_files(con, cid)) == 1
    assert documents.verify_archive(con) == []                        # entfernte Dateien sind kein Fehler
    customer_files.remove_file(con, 12345)                            # unbekannt: nichts passiert
    log = [r["action"] for r in con.execute("SELECT action FROM audit_log WHERE entity='customer_file'")]
    assert log.count("add") == 3 and log.count("delete") == 1 and audit.verify(con)[0]


def test_limits_and_network_paths(con, tmp_path, monkeypatch):
    from app.services import customer_files
    cid = _customer(con)
    big = tmp_path / "gross.png"
    big.write_bytes(b"x" * 2000)
    monkeypatch.setattr(customer_files, "MAX_BYTES", 1000)
    assert "größer als" in customer_files.add_files(con, cid, [big])[1][0]
    assert "Netzwerk" in customer_files.check_file(r"\\server\freigabe\foto.jpg")
    assert customer_files.size_text(500) == "1 KB" and customer_files.size_text(3 * 1024 ** 2 // 2) == "1,5 MB"


def test_customer_with_files_is_only_deactivated(con, tmp_path):
    from app.db import repo
    from app.services import customer_files
    cid = _customer(con)
    customer_files.add_files(con, cid, [_files(tmp_path)[0]])
    repo.deactivate_customer(con, cid)
    row = con.execute("SELECT active FROM customer WHERE id=?", (cid,)).fetchone()
    assert row is not None and row[0] == 0                            # Kunde und Dateien bleiben erhalten
    assert customer_files.list_files(con, cid)


def test_files_in_backup_and_restore(con, tmp_path):
    from app.services import backup, customer_files
    cid = _customer(con)
    customer_files.add_files(con, cid, list(_files(tmp_path)))
    z = backup.create_backup(con)
    with zipfile.ZipFile(z) as zf:
        names = zf.namelist()
    assert sum(n.startswith(f"archiv/kunden/{cid}/") for n in names) == 2
    with zipfile.ZipFile(z) as zf:
        assert len([m for _i, m in backup._restore_members(zf) if m.startswith("archiv/kunden/")]) == 2


def test_upgrade_from_schema_3(tmp_path, monkeypatch):
    monkeypatch.setenv("FAKTURA_DATA_DIR", str(tmp_path / "data"))
    from app.db import database
    c = database.connect()
    database.init_db(c)
    c.execute("DROP TABLE customer_file")
    c.execute("PRAGMA user_version = 3")
    database.init_db(c)
    assert database.schema_version(c) == 4
    assert c.execute("SELECT COUNT(*) FROM customer_file").fetchone()[0] == 0
    c.close()
    assert isinstance(c, sqlite3.Connection)


def test_customer_dialog_files_tab(gui):
    app, ctx, log, mp, tmp = gui
    import os
    from PySide6.QtCore import QMimeData, QPoint, QPointF, Qt, QUrl
    from PySide6.QtGui import QDragEnterEvent, QDropEvent
    from PySide6.QtWidgets import QApplication, QFileDialog
    from app.db import repo
    from app.ui.customers import CustomerDialog
    opened = []
    mp.setattr(os, "startfile", lambda p, *a, **k: opened.append(p), raising=False)
    new = CustomerDialog(None, ctx)
    assert not new.tabs.isTabEnabled(new.files_tab)                   # erst speichern
    cid = _customer(ctx.con)
    dlg = CustomerDialog(None, ctx, repo.get_customer(ctx.con, cid))
    assert dlg.tabs.isTabEnabled(dlg.files_tab) and dlg.ftable.rowCount() == 0
    a, b = _files(tmp)
    mp.setattr(QFileDialog, "getOpenFileNames", staticmethod(lambda *x, **k: ([str(a)], "")))
    dlg.pick_files()
    assert dlg.ftable.rowCount() == 1 and dlg.tabs.tabText(dlg.files_tab) == "Dateien (1)"
    dlg.pick_files()                                                   # doppelt: Hinweis, keine zweite Zeile
    assert dlg.ftable.rowCount() == 1 and any("schon vorhanden" in t for n, t in log if n == "information")

    dlg.show()                                                         # aus dem Explorer hineinziehen
    dlg.tabs.setCurrentIndex(dlg.files_tab)
    app.processEvents()
    mime = QMimeData()
    mime.setUrls([QUrl.fromLocalFile(str(b))])
    enter = QDragEnterEvent(QPoint(5, 5), Qt.CopyAction, mime, Qt.LeftButton, Qt.NoModifier)
    QApplication.sendEvent(dlg.ftable.viewport(), enter)
    assert enter.isAccepted()
    QApplication.sendEvent(dlg.ftable.viewport(), QDropEvent(QPointF(5, 5), Qt.CopyAction, mime, Qt.LeftButton,
                                                             Qt.NoModifier))
    assert dlg.ftable.rowCount() == 2, log

    dlg.ftable.selectRow(0)
    dlg.open_selected_file()
    assert len(opened) == 1 and Path(opened[0]).exists()
    dlg.remove_file()                                                  # Rückfrage wird im Test mit Ja beantwortet
    assert dlg.ftable.rowCount() == 1 and dlg.tabs.tabText(dlg.files_tab) == "Dateien (1)"
    assert not dlg.is_dirty()                                          # Dateien ändern die Stammdaten nicht
    dlg.hide()
