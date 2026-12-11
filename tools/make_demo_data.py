"""Beispieldaten zum Ausprobieren: Firma, Kunden, Angebote, Rechnungen (Vorjahr und laufendes Jahr) mit Zahlungen,
offene und überfällige Posten, Ausgaben in vielen EÜR-Kategorien und Fahrten.

Die Daten landen in einem eigenen Ordner (Standard: demo-daten im Projektordner), nie in den echten Daten:

    python tools/make_demo_data.py [Zielordner]
    Start-Demo.bat                               (legt die Daten beim ersten Mal an und startet damit)

Ein vorhandener Demo-Ordner wird vorher gelöscht (nur, wenn er wie ein Demo-Ordner aussieht).
"""
from __future__ import annotations

import os
import random
import shutil
import stat
import sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MARKER = "KLEINFAKTURA-DEMO"


def _wipe(target: Path) -> None:
    if not target.exists():
        return
    if not (target / MARKER).exists():
        sys.exit(f"{target} ist kein Demo-Ordner (Datei {MARKER} fehlt) – bitte einen anderen Ordner angeben.")

    def unlock(func, path, _exc):
        os.chmod(path, stat.S_IWRITE)
        func(path)
    shutil.rmtree(target, onerror=unlock)


def main() -> None:
    target = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / "demo-daten"
    _wipe(target)
    target.mkdir(parents=True)
    (target / MARKER).write_text("Beispieldaten von tools/make_demo_data.py – darf gelöscht werden.\n", encoding="utf-8")
    os.environ["FAKTURA_DATA_DIR"] = str(target)
    sys.path.insert(0, str(ROOT))

    from app.db import database, repo
    from app.db.database import set_setting
    from app.services import documents, expenses, payments, trips
    from app.ui import setup_wizard

    con = database.connect()
    database.init_db(con)
    rnd = random.Random(42)
    today = date.today()
    this_year, prev_year = today.year, today.year - 1

    for k, v in {
        "company.name": "Muster Energieberatung", "company.owner": "Alex Beispiel", "company.street": "Lindenallee 7",
        "company.zip": "34117", "company.city": "Kassel", "company.phone": "0561 123456",
        "company.email": "info@muster-energie.example", "company.web": "www.muster-energie.example",
        "company.tax_number": "026/123/45678", "company.iban": "DE02120300000000202051", "company.bic": "BYLADEM1001",
        "company.bank": "Beispielbank", "ku.founding_year": str(prev_year - 3),
    }.items():
        set_setting(con, k, v)
    set_setting(con, setup_wizard.DONE_SETTING, "1")

    people = [
        ("Frau", "Erika", "Mustermann", "", "Musterweg 12", "34119", "Kassel"),
        ("Herr", "Jonas", "Weber", "", "Am Bach 3", "34225", "Baunatal"),
        ("Frau", "Sabine", "Krüger", "", "Bergstraße 41", "34131", "Kassel"),
        ("Herr", "Mehmet", "Yılmaz", "", "Gartenweg 8", "34233", "Fuldatal"),
        ("", "", "", "Wohnbau Nordhessen GmbH", "Industriestraße 20", "34123", "Kassel"),
        ("Frau", "Lena", "Schäfer", "", "Kirchplatz 2", "34246", "Vellmar"),
        ("Herr", "Thomas", "Becker", "", "Feldstraße 15", "34308", "Bad Emstal"),
        ("", "", "", "Autohaus Fischer KG", "Leipziger Straße 101", "34123", "Kassel"),
        ("Frau", "Petra", "Hoffmann", "", "Ahornweg 5", "34277", "Fuldabrück"),
        ("Herr", "Daniel", "Richter", "", "Schulstraße 9", "34260", "Kaufungen"),
    ]
    customers = []
    for sal, first, last, comp, street, zip_, city in people:
        customers.append(repo.save_customer(con, {
            "salutation": sal, "first_name": first, "last_name": last, "company": comp, "street": street,
            "zip": zip_, "city": city, "country": "DE",
            "email": f"{(last or comp.split()[0]).lower()}@beispiel.example"}))

    services = [
        ("Energieberatung vor Ort", "Begehung, Aufnahme der Gebäudedaten", "Stunden", 9500, (3, 6)),
        ("Heizlastberechnung", "raumweise nach DIN EN 12831", "Pauschal", 45000, (1, 1)),
        ("Individueller Sanierungsfahrplan", "inkl. Bericht und Besprechung", "Pauschal", 130000, (1, 1)),
        ("Energieausweis (Bedarf)", "Wohngebäude", "Stück", 39000, (1, 1)),
        ("Baubegleitung", "Vor-Ort-Termin und Dokumentation", "Stunden", 9500, (2, 5)),
        ("Hydraulischer Abgleich, Berechnung", "Verfahren B", "Pauschal", 32000, (1, 1)),
        ("Fahrtkosten", "", "km", 50, (40, 120)),
    ]

    def lines_for():
        picks = rnd.sample(services[:-1], rnd.choice([1, 1, 2]))
        out = []
        for title, desc, unit, price, (lo, hi) in picks + ([services[-1]] if rnd.random() < 0.4 else []):
            out.append({"title": title, "description": desc, "quantity": str(rnd.randint(lo, hi)), "unit": unit,
                        "unit_price_cents": price})
        return out

    def make_doc(doc_type, cid, on: date, lines, subject=""):
        d = documents.new_draft(con, doc_type, cid)
        d["doc_date"] = on.isoformat()
        d["subject"] = subject
        if doc_type == "rechnung":
            d["service_date"] = (on - timedelta(days=rnd.randint(1, 10))).isoformat()
            d["due_date"] = (on + timedelta(days=14)).isoformat()
        else:
            d["service_date"] = None
            d["valid_until"] = (on + timedelta(days=30)).isoformat()
        return documents.save_draft(con, d, lines)

    # Rechnungen: Vorjahr ganz, laufendes Jahr bis heute, chronologisch (die Nummern laufen mit dem Datum)
    count = {"rechnungen": 0, "zahlungen": 0, "angebote": 0}
    day = date(prev_year, 1, 8)
    while day <= today - timedelta(days=1):
        season = 1.4 if day.month in (2, 3, 10, 11) else (0.6 if day.month in (7, 8, 12) else 1.0)
        if rnd.random() < 0.095 * season:
            did = make_doc("rechnung", rnd.choice(customers), day, lines_for())
            documents.finalize(con, did)
            count["rechnungen"] += 1
            total = documents.get_document(con, did)["total_gross_cents"]
            age = (today - day).days
            pay_on = day + timedelta(days=rnd.randint(4, 30))
            if age > 60 or (age > 25 and rnd.random() < 0.75) or (pay_on < today and rnd.random() < 0.4):
                if pay_on >= today:
                    pay_on = today - timedelta(days=1)
                if rnd.random() < 0.08 and total > 20000:          # Teilzahlung, Rest kommt später
                    part = total // 2
                    payments.add_payment(con, did, pay_on.isoformat(), part)
                    later = pay_on + timedelta(days=20)
                    if later < today:
                        payments.add_payment(con, did, later.isoformat(), total - part)
                        count["zahlungen"] += 1
                else:
                    payments.add_payment(con, did, pay_on.isoformat(), total,
                                         "Bar" if rnd.random() < 0.1 else "Überweisung")
                count["zahlungen"] += 1
        day += timedelta(days=1)

    # Angebote: einige offen, eines abgelaufen, ein Entwurf
    for i, on in enumerate([today - timedelta(days=50), today - timedelta(days=12), today - timedelta(days=3)]):
        did = make_doc("angebot", customers[i + 4], on, lines_for(), "Angebot Sanierungsfahrplan")
        documents.finalize(con, did)
        count["angebote"] += 1
    make_doc("angebot", customers[9], today, lines_for(), "Entwurf: Heizlast und Abgleich")
    make_doc("rechnung", customers[2], today, lines_for(), "Entwurf zum Ausprobieren")

    # Ausgaben in verschiedenen EÜR-Kategorien
    exp_plan = [
        ("waren", "Bauhaus", "Messmaterial, Klebeband, Kleinteile", 4890, "19"),
        ("fremdleistung", "Thermografie Meyer", "Wärmebildaufnahmen Projekt Weber", 35000, "19"),
        ("gwg", "Thomann", "Blower-Door-Zubehör", 61900, "19"),
        ("afa", "Testo Shop", "Messgerät Abgas/Feuchte", 189000, "19"),
        ("telekom", "Telekom", "Mobilfunk, betrieblicher Anteil", 2499, "19"),
        ("reise", "Deutsche Bahn", "Fahrt zur Fachmesse", 8940, "7"),
        ("fortbildung", "Energieeffizienz-Akademie", "Pflichtfortbildung Energieeffizienz-Experte", 49000, "19"),
        ("beratung", "Steuerbüro Klein", "Jahresabschluss / EÜR", 59500, "19"),
        ("beitraege", "Berufshaftpflicht AG", "Haftpflichtversicherung", 42000, "0"),
        ("werbung", "Druckerei Nord", "Flyer und Visitenkarten", 11900, "19"),
        ("uebrige", "Software GmbH", "Lizenz Berechnungssoftware", 34900, "19"),
        ("uebrige", "Deutsche Post", "Porto", 1170, "0"),
        ("geschenke", "Feinkost Alt", "Präsentkorb Kunde", 4500, "19"),
        ("bewirtung", "Gasthaus Linde", "Besprechung mit Architekt", 6840, "19"),
        ("homeoffice", "", "Homeoffice-Pauschale", 6000, "0"),
    ]
    n_exp = 0
    for year in (prev_year, this_year):
        last = date(year, 12, 31) if year < this_year else today
        for cat, supplier, desc, cents, vat in exp_plan:
            on = date(year, 1, 1) + timedelta(days=rnd.randint(0, (last - date(year, 1, 1)).days))
            data = {"exp_date": on.isoformat(), "category": cat, "supplier": supplier, "description": desc,
                    "amount_cents": int(cents * rnd.uniform(0.85, 1.15)), "vat_rate": vat,
                    "payment_method": "Überweisung"}
            if cat == "afa":
                data["useful_life"] = 5
            expenses.save_expense(con, data)
            n_exp += 1
        for _ in range(4):
            on = date(year, 1, 1) + timedelta(days=rnd.randint(0, (last - date(year, 1, 1)).days))
            expenses.save_expense(con, {"exp_date": on.isoformat(), "category": "fahrt", "km": str(rnd.randint(20, 90)),
                                        "description": "Fahrt zur Kundin / zum Kunden"})
            n_exp += 1

    # Fahrtenbuch
    n_trips = 0
    for _ in range(14):
        on = today - timedelta(days=rnd.randint(1, 300))
        c = repo.get_customer(con, rnd.choice(customers))
        trips.save_trip(con, {"trip_date": on.isoformat(), "destination": f"{c['street']}, {c['zip']} {c['city']}",
                              "purpose": rnd.choice(["Vor-Ort-Termin", "Baubegleitung", "Abschlussbesprechung"]),
                              "km_one_way": str(rnd.randint(5, 40)), "round_trip": 1, "customer_id": c["id"]})
        n_trips += 1

    con.close()
    print(f"Demo-Daten in {target}:")
    print(f"  {len(customers)} Kunden, {count['rechnungen']} Rechnungen ({count['zahlungen']} Zahlungen), "
          f"{count['angebote']} Angebote, 2 Entwürfe, {n_exp} Ausgaben, {n_trips} Fahrten")


if __name__ == "__main__":
    main()
