"""Kleinunternehmer-Wächter (§ 19 UStG, Fassung ab 01.01.2025).

- Vorjahresumsatz max. 25.000 € (netto) und
- Umsatz im laufenden Jahr max. 100.000 € – wird diese Grenze im laufenden Jahr überschritten,
  entfällt die Steuerbefreiung SOFORT ab dem Umsatz, mit dem die Grenze überschritten wird.
- Im Jahr der Gründung gilt stattdessen die 25.000-€-Grenze für das laufende Jahr (ebenfalls sofort).
Maßgeblich ist der Gesamtumsatz nach vereinnahmten Entgelten (Ist), umschaltbar auf berechnete (Soll).
Hinweis: keine Steuerberatung – im Zweifel Steuerberater fragen.
"""
from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from datetime import date

from app.db.database import get_cents_setting, get_int_setting, get_setting
from app.money import fmt_eur


# Regelbesteuerung wird nur eingeschränkt unterstützt – überall dort anzeigen, wo sie gewählt werden kann
REGEL_LABEL = "Regelbesteuerung – Umsatzsteuer ausweisen (eingeschränkt)"
REGEL_HINWEIS = (
    "Regelbesteuerung wird nur eingeschränkt unterstützt: Rechnungen mit Umsatzsteuer (auch 7 %/19 % gemischt und "
    "als E-Rechnung) werden korrekt erstellt. Nicht unterstützt sind die Umsatzsteuer-Voranmeldung, das Buchen der "
    "Umsatzsteuer im DATEV-Export, Umsatz- und Vorsteuer in den EÜR-Werten (Abschreibungen und Bewirtung werden "
    "brutto gerechnet), der Abzug von Abschlagsrechnungen in Schlussrechnungen sowie Reverse Charge und "
    "innergemeinschaftliche Leistungen. Bitte Buchhaltung und Steuererklärung mit dem Steuerberater abstimmen.")


@dataclass
class KUStatus:
    year: int
    basis: str
    prev_year_cents: int
    curr_year_cents: int
    limit_prev_cents: int
    limit_curr_cents: int
    warn_percent: int
    founding_year: int | None = None

    @property
    def founded_this_year(self) -> bool:
        return self.founding_year == self.year

    @property
    def current_limit_cents(self) -> int:
        """Grenze, ab der im laufenden Jahr sofort Umsatzsteuer anfällt (im Gründungsjahr die Vorjahresgrenze)."""
        return self.limit_prev_cents if self.founded_this_year else self.limit_curr_cents

    @property
    def prev_ratio(self) -> float:
        return self.prev_year_cents / self.limit_prev_cents if self.limit_prev_cents else 0

    @property
    def curr_ratio(self) -> float:
        limit = self.current_limit_cents
        return self.curr_year_cents / limit if limit else 0

    @property
    def eligible_this_year(self) -> bool:
        return self.prev_year_cents <= self.limit_prev_cents

    def warnings(self) -> list[str]:
        w = []
        if not self.eligible_this_year:
            w.append(f"Vorjahresumsatz {self.year - 1} über {self.limit_prev_cents // 100:,} € – "
                     f"Kleinunternehmerregelung ist {self.year} nicht anwendbar!".replace(",", "."))
        limit = self.current_limit_cents
        where = "im Gründungsjahr" if self.founded_this_year else "im laufenden Jahr"
        if self.curr_year_cents > limit:
            w.append(f"Umsatzgrenze {limit // 100:,} € {where} überschritten – "
                     "ab sofort Regelbesteuerung!".replace(",", "."))
        elif self.curr_ratio * 100 >= self.warn_percent:
            w.append(f"Umsatz {self.year} hat {self.curr_ratio:.0%} der Grenze von "
                     f"{limit // 100:,} € {where} erreicht.".replace(",", "."))
        # Prognose für das Folgejahr: Umsatz dieses Jahres ist der Vorjahresumsatz von nächstem Jahr
        if self.founded_this_year:
            pass  # Gründungsjahr: die 25.000-€-Grenze gilt schon jetzt (siehe oben)
        elif self.curr_year_cents > self.limit_prev_cents:
            w.append(f"Umsatz {self.year} liegt über {self.limit_prev_cents // 100:,} € – "
                     f"ab {self.year + 1} ist die Kleinunternehmerregelung nicht mehr möglich.".replace(",", "."))
        elif self.limit_prev_cents and self.curr_year_cents * 100 >= self.limit_prev_cents * self.warn_percent:
            w.append(f"Umsatz {self.year} hat {self.curr_year_cents / self.limit_prev_cents:.0%} der "
                     f"25.000-€-Grenze erreicht (relevant für {self.year + 1}).")
        return w


def revenue_cents(con: sqlite3.Connection, year: int, basis: str) -> int:
    y = f"{year:04d}"
    if basis == "soll":
        # berechnete Entgelte: Rechnungen + Stornos (negativ), netto
        row = con.execute(
            "SELECT COALESCE(SUM(total_net_cents),0) FROM document WHERE status='festgeschrieben' "
            "AND doc_type IN ('rechnung','storno') AND substr(doc_date,1,4)=?", (y,)).fetchone()
        return int(row[0])
    # vereinnahmte Entgelte: Zahlungseingänge im Jahr, bei Regel-Rechnungen ohne die enthaltene USt. Mahngebühren sind
    # Schadensersatz, kein Entgelt, und zählen nicht zum Umsatz nach § 19 UStG.
    from app.services.payments import payment_parts
    return sum(p["revenue_net_cents"] for p in payment_parts(con, year))


def status(con: sqlite3.Connection, year: int | None = None) -> KUStatus:
    year = year or date.today().year
    basis = get_setting(con, "ku.basis", "ist")
    return KUStatus(
        year=year,
        basis=basis,
        prev_year_cents=revenue_cents(con, year - 1, basis),
        curr_year_cents=revenue_cents(con, year, basis),
        limit_prev_cents=get_cents_setting(con, "ku.limit_prev", "25000"),
        limit_curr_cents=get_cents_setting(con, "ku.limit_curr", "100000"),
        warn_percent=get_int_setting(con, "ku.warn_percent", "80"),
        founding_year=founding_year(con),
    )


def founding_year(con: sqlite3.Connection) -> int | None:
    """Gründungsjahr aus den Einstellungen (leer = Gründung liegt vor dem Einsatz des Programms)."""
    value = get_setting(con, "ku.founding_year", "").strip()
    return int(value) if value.isdigit() else None


def check_before_finalize(con: sqlite3.Connection, doc: dict) -> list[str]:
    """Warnungen, bevor eine Rechnung als Kleinunternehmer festgeschrieben wird."""
    if doc.get("tax_mode") != "kleinunternehmer" or doc.get("doc_type") != "rechnung":
        return []
    year = int((doc.get("doc_date") or date.today().isoformat())[:4])
    st = status(con, year)
    msgs = []
    if not st.eligible_this_year:
        msgs.append(f"Der Vorjahresumsatz ({fmt_eur(st.prev_year_cents)}) liegt über der Grenze von "
                    f"{fmt_eur(st.limit_prev_cents)}. Für {year} darf die Kleinunternehmerregelung "
                    "nicht angewendet werden.")
    # Für die Grenze im laufenden Jahr zählen wir konservativ alle berechneten Umsätze (Soll) + diese Rechnung,
    # da offene Rechnungen im Laufe des Jahres vereinnahmt werden.
    soll = revenue_cents(con, year, "soll")
    projected = max(soll, st.curr_year_cents) + int(doc.get("total_net_cents") or 0)
    if projected > st.current_limit_cents:
        where = " (Gründungsjahr)" if st.founded_this_year else ""
        msgs.append(f"Mit dieser Rechnung würde der Umsatz {year} ({fmt_eur(projected)}) die Grenze von "
                    f"{fmt_eur(st.current_limit_cents)}{where} überschreiten. Die Steuerbefreiung entfällt ab diesem "
                    "Umsatz – Rechnung mit Umsatzsteuer ausstellen (Einstellungen → Steuer).")
    return msgs


def projection_warnings(st: KUStatus, today: date | None = None) -> list[str]:
    """Frühwarnung aus der Hochrechnung bis Jahresende – nur, solange die Grenzen noch nicht ohnehin gemeldet werden."""
    from app.services.statistics import project_year
    today = today or date.today()
    if today.year != st.year:
        return []
    proj = project_year(st.curr_year_cents, today)
    if proj is None:
        return []
    w = []
    limit = st.current_limit_cents
    if st.curr_year_cents <= limit and proj > limit and st.curr_ratio * 100 < st.warn_percent:
        where = "im Gründungsjahr" if st.founded_this_year else "im laufenden Jahr"
        w.append(f"Hochgerechnet auf das ganze Jahr ergibt sich ein Umsatz von etwa {fmt_eur(proj)} – über der Grenze "
                 f"von {fmt_eur(limit)} {where}. Wird sie überschritten, entfällt die Befreiung sofort.")
    if (not st.founded_this_year and st.limit_prev_cents
            and st.curr_year_cents * 100 < st.limit_prev_cents * st.warn_percent and proj > st.limit_prev_cents):
        w.append(f"Hochgerechnet auf das ganze Jahr ergibt sich ein Umsatz von etwa {fmt_eur(proj)} – über "
                 f"{fmt_eur(st.limit_prev_cents)}. Dann wäre die Kleinunternehmerregelung ab {st.year + 1} nicht "
                 "mehr möglich.")
    return w
