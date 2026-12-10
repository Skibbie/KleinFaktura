"""Umsatzstatistik: Zahlungseingänge je Monat und eine einfache Hochrechnung bis zum Jahresende.

Die Hochrechnung ist linear (bisheriger Umsatz / vergangene Tage × Tage des Jahres) und erst ab dem 60. Tag des
Jahres aussagekräftig. Sie ist eine grobe Orientierung, keine Prognose im kaufmännischen Sinn.
"""
from __future__ import annotations

import sqlite3
from calendar import isleap
from dataclasses import dataclass
from datetime import date

MIN_DAYS_FOR_PROJECTION = 60
MONTHS_SHORT = ["Jan", "Feb", "Mär", "Apr", "Mai", "Jun", "Jul", "Aug", "Sep", "Okt", "Nov", "Dez"]


def monthly_revenue(con: sqlite3.Connection, year: int) -> list[int]:
    """Zahlungseingänge (brutto, wie „Eingegangen“ in der Übersicht) je Monat, Index 0 = Januar."""
    months = [0] * 12
    for m, cents in con.execute("SELECT CAST(substr(pay_date,6,2) AS INTEGER), COALESCE(SUM(amount_cents),0) FROM payment "
                                "WHERE substr(pay_date,1,4)=? GROUP BY 1", (f"{year:04d}",)):
        if m and 1 <= m <= 12:
            months[m - 1] = int(cents)
    return months


def project_year(cents_so_far: int, today: date) -> int | None:
    """Lineare Hochrechnung auf das ganze Jahr; None, solange zu wenige Tage vergangen sind."""
    day = today.timetuple().tm_yday
    if day < MIN_DAYS_FOR_PROJECTION:
        return None
    days = 366 if isleap(today.year) else 365
    return round(cents_so_far * days / day)


@dataclass
class RevenueStats:
    year: int
    months: list[int]
    prev_months: list[int]
    projection_cents: int | None

    @property
    def total_cents(self) -> int:
        return sum(self.months)

    @property
    def prev_total_cents(self) -> int:
        return sum(self.prev_months)

    @property
    def prev_same_period_cents(self) -> int:
        """Vorjahr bis einschließlich des aktuellen Monats (für den Vergleich „bis heute“)."""
        return sum(self.prev_months[:self.current_month])

    current_month: int = 12


def revenue_stats(con: sqlite3.Connection, today: date | None = None) -> RevenueStats:
    today = today or date.today()
    months = monthly_revenue(con, today.year)
    return RevenueStats(year=today.year, months=months, prev_months=monthly_revenue(con, today.year - 1),
                        projection_cents=project_year(sum(months), today), current_month=today.month)
