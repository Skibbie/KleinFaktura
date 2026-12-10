"""Issue 12 und Rückmeldung Reifen-Service: Logo-Größe, Wareneinkauf, EÜR als PDF, Umsatz je Monat + Hochrechnung."""
from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from test_core import _customer, _fake_pdf, _invoice, con  # noqa: E402,F401  (Fixture)
from test_gui import gui  # noqa: E402,F401  (Fixture)


# ------------------------------------------------------------------ Logo
def test_logo_never_reaches_address_field():
    from reportlab.lib.units import mm
    from app.output.pdf_invoice import LOGO_MAX_H, LOGO_MAX_W, logo_size
    for px in [(2196, 793), (500, 500), (300, 900), (4000, 200), (1, 1)]:
        w, h = logo_size(*px)
        assert w <= LOGO_MAX_W + 1e-6 and h <= LOGO_MAX_H + 1e-6
        assert 15 * mm + h < 50 * mm                       # Rücksendeangabe beginnt 50 mm unter der Oberkante
        assert abs(w / h - px[0] / px[1]) < 1e-6           # Seitenverhältnis bleibt
    w, h = logo_size(2196, 793)
    assert abs(w - 68 * mm) < 1e-6                         # bisheriges Querformat-Logo unverändert
    assert logo_size(500, 500) == (LOGO_MAX_H, LOGO_MAX_H)
    assert logo_size(0, 0) == (LOGO_MAX_W, LOGO_MAX_H)


def test_square_logo_on_real_pdf(con, tmp_path):
    from PIL import Image
    from app.db.database import set_setting
    from app.services import documents
    logo = tmp_path / "quadrat.png"
    Image.new("RGB", (600, 600), "red").save(logo)
    set_setting(con, "company.logo", str(logo))
    did = _invoice(con, _customer(con))
    doc = documents.finalize(con, did)
    assert Path(doc["pdf_path"]).read_bytes()[:5] == b"%PDF-"


# ------------------------------------------------------------------ Wareneinkauf
def test_wareneinkauf_category_in_euer(con):
    from app.services import expenses
    cat = expenses.CAT["waren"]
    assert "Waren, Rohstoffe" in cat.area and cat in expenses.selectable_categories()
    expenses.save_expense(con, {"exp_date": "2026-03-01", "supplier": "Reifengroßhandel", "category": "waren",
                                "amount_cents": 48000})
    v = expenses.euer_values(con, 2026)
    assert {a.key: a.amount_cents for a in v["areas"]} == {"waren": 48000}
    assert v["expense_cents"] == 48000


# ------------------------------------------------------------------ EÜR als PDF
def test_euer_pdf(con, tmp_path):
    from app.db.database import set_setting
    from app.services import documents, expenses, payments
    did = _invoice(con, _customer(con), on="2026-03-01")
    documents.finalize(con, did, pdf_writer=_fake_pdf)
    payments.add_payment(con, did, "2026-03-10", "720")
    expenses.save_expense(con, {"exp_date": "2026-03-01", "supplier": "Reifengroßhandel", "category": "waren",
                                "amount_cents": 48000})
    expenses.save_expense(con, {"exp_date": "2026-06-01", "supplier": "Gasthaus", "category": "bewirtung",
                                "amount_cents": 10000})
    data = expenses.euer_report_data(con, 2026)
    assert data["kleinunternehmer"] and data["income_cents"] == 72000 and len(data["expenses"]) == 2
    assert data["expenses"][0]["supplier"] == "Reifengroßhandel"          # chronologisch
    out = expenses.write_euer_pdf(con, 2026, tmp_path / "out" / "euer.pdf")
    assert out.read_bytes()[:5] == b"%PDF-"
    set_setting(con, "tax.mode", "regel")
    assert expenses.write_euer_pdf(con, 2026, tmp_path / "regel.pdf").exists()
    assert expenses.write_euer_pdf(con, 2019, tmp_path / "leer.pdf").exists()   # Jahr ohne Daten


def test_euer_page_pdf_button(gui):
    app, ctx, log, mp, tmp = gui
    from PySide6.QtWidgets import QFileDialog
    from app.services import expenses
    from app.ui.expenses_page import EuerPage
    last = date.today().year - 1
    expenses.save_expense(ctx.con, {"exp_date": f"{last}-04-01", "supplier": "Teile AG", "category": "waren",
                                    "amount_cents": 11900})
    page = EuerPage(ctx)
    page.year.setCurrentIndex(page.year.findData(last))
    out = tmp / "euer.pdf"
    answers = [str(out), "", str(tmp / "gibt-es-nicht" / "x" / "\0.pdf")]
    mp.setattr(QFileDialog, "getSaveFileName", staticmethod(lambda *a, **k: (answers.pop(0), "")))
    page.export_pdf()
    assert out.read_bytes()[:5] == b"%PDF-"
    page.export_pdf()                                       # Dialog abgebrochen: nichts passiert
    page.export_pdf()                                       # ungültiger Pfad: Fehlermeldung statt Absturz
    assert any(n == "critical" for n, _ in log)


# ------------------------------------------------------------------ Umsatz + Hochrechnung
def test_monthly_revenue_and_projection(con):
    from app.services import documents, payments, statistics
    cid = _customer(con)
    for on, pay_on in [("2025-02-01", "2025-02-10"), ("2026-01-05", "2026-01-20"), ("2026-03-01", "2026-03-15")]:
        did = _invoice(con, cid, on=on)
        documents.finalize(con, did, pdf_writer=_fake_pdf)
        payments.add_payment(con, did, pay_on, "720")
    months = statistics.monthly_revenue(con, 2026)
    assert months[0] == 72000 and months[2] == 72000 and sum(months) == 144000
    assert statistics.project_year(10000, date(2026, 2, 1)) is None          # zu früh im Jahr
    assert statistics.project_year(36500, date(2026, 3, 1)) == round(36500 * 365 / 60)   # 1. März = 60. Tag
    assert statistics.project_year(36600, date(2028, 12, 31)) == 36600            # Schaltjahr, letzter Tag
    rs = statistics.revenue_stats(con, date(2026, 4, 30))
    assert rs.total_cents == 144000 and rs.prev_total_cents == 72000 and rs.prev_same_period_cents == 72000
    assert rs.projection_cents == round(144000 * 365 / 120)


def test_projection_warnings():
    from app.services.kleinunternehmer import KUStatus, projection_warnings

    def st(curr, founding=None):
        return KUStatus(year=2026, basis="ist", prev_year_cents=0, curr_year_cents=curr, limit_prev_cents=2500000,
                        limit_curr_cents=10000000, warn_percent=80, founding_year=founding)

    july = date(2026, 7, 2)                                 # Tag 183 ≈ halbes Jahr
    assert projection_warnings(st(1000000), july) == []     # hochgerechnet ~20.000 €
    w = projection_warnings(st(1500000), july)              # hochgerechnet ~30.000 € > 25.000 €
    assert len(w) == 1 and "ab 2027" in w[0]
    assert projection_warnings(st(2100000), july) == []     # 84 %: meldet schon warnings() selbst
    assert len(projection_warnings(st(6000000), july)) == 1  # ~120.000 € > 100.000 € (25.000 € schon überschritten)
    w = projection_warnings(st(1500000, founding=2026), july)
    assert len(w) == 1 and "Gründungsjahr" in w[0]
    assert projection_warnings(st(1500000), date(2026, 1, 15)) == []   # zu früh
    assert projection_warnings(st(1500000), date(2027, 7, 2)) == []    # anderes Jahr


def test_dashboard_revenue_card(gui):
    app, ctx, log, mp, tmp = gui
    from app.services import documents, payments
    from app.ui.dashboard import Dashboard
    did = _invoice(ctx.con, _customer(ctx.con), on=date.today().isoformat())
    documents.finalize(ctx.con, did, pdf_writer=_fake_pdf)
    payments.add_payment(ctx.con, did, date.today().isoformat(), "720")
    dash = Dashboard(ctx, lambda *_: None)
    m = date.today().month
    assert dash.rev_cells[1][m - 1].text() == "720 €" and dash.rev_cells[1][12].text() == "720 €"
    if m < 12:
        assert dash.rev_cells[1][m].text() == ""            # zukünftige Monate bleiben leer
    assert dash.rev_cells[0][12].text() == "–"              # Vorjahr ohne Umsatz
    assert "Hochrechnung" in dash.rev_proj.text()


# ------------------------------------------------------------------ Logo-Größe, Randbeschnitt, Muster-PDF
def test_logo_size_levels_keep_address_field_free():
    from reportlab.lib.units import mm
    from app.output.pdf_invoice import LOGO_SIZES, logo_size
    for size, (max_w, max_h, top) in LOGO_SIZES.items():
        for px in [(2196, 793), (500, 500), (300, 900), (4000, 200)]:
            w, h = logo_size(*px, size=size)
            assert w <= max_w + 1e-6 and h <= max_h + 1e-6
            assert top + h <= 47 * mm                       # Rücksendeangabe (7 pt, Grundlinie 50 mm) bleibt frei
    assert logo_size(500, 500, "unbekannt") == logo_size(500, 500)
    assert logo_size(500, 500, "klein")[1] < logo_size(500, 500)[1] < logo_size(500, 500, "gross")[1]


def test_trim_logo():
    from PIL import Image, ImageDraw
    from app.output.pdf_invoice import trim_logo
    im = Image.new("RGB", (600, 400), "white")
    ImageDraw.Draw(im).rectangle((100, 50, 299, 149), fill=(250, 250, 180))   # helles Gelb ist kein Rand
    assert trim_logo(im).size == (200, 100)
    t = Image.new("RGBA", (300, 300), (0, 0, 0, 0))
    ImageDraw.Draw(t).rectangle((10, 20, 59, 39), fill=(0, 0, 0, 255))
    assert trim_logo(t).size == (50, 20)
    blank = Image.new("RGB", (50, 50), "white")
    assert trim_logo(blank) is blank                         # nur Rand: unverändert
    full = Image.new("RGB", (50, 50), "black")
    assert trim_logo(full) is full                           # kein Rand: unverändert


def test_sample_pdf_with_trimmed_big_logo(con, tmp_path):
    from PIL import Image, ImageDraw
    from app.db.database import company, set_setting
    from app.output.pdf_invoice import write_document_pdf
    from app.services import documents
    logo = tmp_path / "logo.jpg"
    im = Image.new("RGB", (800, 800), "white")
    ImageDraw.Draw(im).ellipse((200, 300, 600, 500), fill="navy")
    im.save(logo)
    for k, v in [("company.logo", str(logo)), ("company.logo_size", "gross"), ("company.logo_trim", "1")]:
        set_setting(con, k, v)
    data = documents.sample_render_data(con, company(con))
    assert data["number"] == "MUSTER" and not data["final"] and data["company"]["logo_size"] == "gross"
    assert write_document_pdf(data, tmp_path / "muster.pdf").read_bytes()[:5] == b"%PDF-"
    did = _invoice(con, _customer(con))                     # echter Beleg: Einstellungen im Firmen-Schnappschuss
    doc = documents.finalize(con, did)
    assert '"logo_trim": "1"' in doc["company_json"] and Path(doc["pdf_path"]).exists()
    Path(logo).write_bytes(b"kaputt")                       # unlesbares Logo: Beleg trotzdem
    assert write_document_pdf(data, tmp_path / "ohne.pdf").exists()


def test_settings_logo_options_and_sample(gui):
    import tempfile
    app, ctx, log, mp, tmp = gui
    import os
    from app.db.database import get_setting
    from app.ui.settings_page import SettingsPage
    opened = []
    mp.setattr(os, "startfile", lambda p, *a, **k: opened.append(p), raising=False)
    mp.setattr(tempfile, "tempdir", str(tmp / "temp"))
    page = SettingsPage(ctx)
    assert page.logo_size.currentData() == "mittel" and not page.checks["company.logo_trim"].isChecked()
    clean = page._snapshot()
    page.logo_size.setCurrentIndex(page.logo_size.findData("gross"))
    page.checks["company.logo_trim"].setChecked(True)
    assert page._snapshot() != clean                        # ungespeicherte Änderung wird erkannt
    page.show_sample()
    page.show_sample()                                      # zweites Muster: eigener Dateiname
    assert len(opened) == 2 and opened[0] != opened[1] and all(Path(p).exists() for p in opened)
    assert get_setting(ctx.con, "company.logo_size") == "mittel"   # Muster speichert nichts
    assert page.save(quiet=True)
    assert get_setting(ctx.con, "company.logo_size") == "gross" and get_setting(ctx.con, "company.logo_trim") == "1"
    page.logo_size.setCurrentIndex(0)
    page._reload_values()
    assert page.logo_size.currentData() == "gross"


# ------------------------------------------------------------------ vollständige EÜR-Bereiche mit DATEV-Konten
def test_full_category_list_with_accounts():
    import re
    from app.services import expenses
    keys = [c.key for c in expenses.CATEGORIES]
    old = {"uebrige", "telekom", "fortbildung", "fremdleistung", "raum", "homeoffice", "fahrt", "kfz", "reise", "gwg",
           "afa", "bewirtung", "geschenke"}
    assert old <= set(keys) and len(keys) == len(set(keys))      # gespeicherte Schlüssel bleiben gültig
    assert {"waren", "personal", "beratung", "miete_geraete", "beitraege", "werbung", "verpflegung"} <= set(keys)
    assert keys[0] == "waren"                                     # Reihenfolge wie in der Anlage EÜR
    for c in expenses.CATEGORIES:
        assert re.fullmatch(r"[34]\d{3}", c.skr03) and re.fullmatch(r"[56]\d{3}", c.skr04), c.key
    assert expenses.CAT["waren"].accounts == "SKR03 3200"
    # Stichproben gegen DATEV-Kontenrahmen 2026 (SKR03 Art.-Nr. 11174, SKR04 Art.-Nr. 11175)
    assert (expenses.CAT["homeoffice"].skr03, expenses.CAT["homeoffice"].skr04) == ("4287", "6347")  # Tagespauschale
    assert "4288" in expenses.CAT["homeoffice"].hint                                                  # Arbeitszimmer
    assert "4195" in expenses.CAT["personal"].hint and "4380" in expenses.CAT["beitraege"].hint
    assert expenses.Category("x", "x", "x").accounts == ""


def test_accounts_in_euer_values_and_pdf(con, tmp_path):
    from app.services import expenses
    expenses.save_expense(con, {"exp_date": "2026-05-01", "supplier": "Druckerei", "category": "werbung", "amount_cents": 5000})
    expenses.save_expense(con, {"exp_date": "2026-10-15", "supplier": "Technik", "category": "afa",
                                "amount_cents": 120000, "useful_life": 3})
    areas = {a.key: a for a in expenses.euer_values(con, 2026)["areas"]}
    assert areas["werbung"].accounts == "SKR03 4600"
    assert areas["afa"].accounts == "SKR03 4830"
    assert expenses.write_euer_pdf(con, 2026, tmp_path / "e.pdf").exists()


def test_bank_rules_for_new_categories():
    from app.importers.bank_csv import guess_category
    assert guess_category("Steuerberater Müller", "Rechnung 12") == "beratung"
    assert guess_category("Lohnbüro Schmidt", "") == "beratung"            # nicht „übrige“ wegen „büro“
    assert guess_category("Allianz", "Betriebshaftpflichtversicherung") == "beitraege"
    assert guess_category("Handwerkskammer", "Beitrag 2026") == "beitraege"
    assert guess_category("HUK-Coburg", "Kfz-Versicherung") == "kfz"        # Kfz-Versicherung bleibt Kfz
    assert guess_category("Sparkasse", "Kontoführung") == "uebrige"


def test_euer_page_shows_accounts(gui):
    app, ctx, log, mp, tmp = gui
    from app.services import expenses
    from app.ui.expenses_page import EuerPage, ExpenseDialog
    last = date.today().year - 1
    expenses.save_expense(ctx.con, {"exp_date": f"{last}-04-01", "supplier": "Teile AG", "category": "waren",
                                    "amount_cents": 11900})
    page = EuerPage(ctx)
    page.year.setCurrentIndex(page.year.findData(last))
    assert page.table.item(1, 2).text() == "SKR03 3200" and page.table.item(1, 3).text() == "119,00 €"
    assert page.table.item(0, 2).text() == ""                            # Einnahmen ohne Konto
    dlg = ExpenseDialog(None, ctx)
    dlg.category.setCurrentIndex(dlg.category.findData("beratung"))
    assert "SKR03 4950" in dlg.cat_hint.text() and "SKR04" not in dlg.cat_hint.text()
