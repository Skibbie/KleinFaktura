"""Dateien zum Kunden: Fotos und PDFs (z.B. Baustellenbilder, Fahrzeugschein, Skizzen).

Die Dateien werden unverändert in den Datenordner kopiert (archiv/kunden/<Kunden-ID>/) und kommen dadurch mit in die
Datensicherung. Anders als Rechnungen und Ausgabenbelege sind sie keine Buchungsbelege und dürfen wieder entfernt
werden; Hinzufügen und Entfernen stehen im Protokoll.
"""
from __future__ import annotations

import hashlib
import os
import re
import sqlite3
import stat
from datetime import date
from pathlib import Path

from app import config
from app.db.database import transaction
from app.services import audit

ALLOWED_SUFFIXES = {".pdf", ".jpg", ".jpeg", ".png", ".heic"}
FILE_FILTER = "PDF und Bilder (*.pdf *.jpg *.jpeg *.png *.heic)"
MAX_BYTES = 100 * 1024 ** 2


def customer_dir(customer_id: int) -> Path:
    return config.archive_dir() / "kunden" / str(int(customer_id))


def check_file(src: Path | str) -> str:
    """Fehlermeldung, wenn die Datei nicht übernommen werden kann, sonst ""."""
    src = Path(src)
    if config.is_risky_file(src) or src.suffix.lower() not in ALLOWED_SUFFIXES:
        return f"„{src.name}“: Erlaubt sind PDF-Dateien und Bilder (JPG, PNG, HEIC)."
    if config.is_unc(src):
        return f"„{src.name}“: Dateien von Netzwerkfreigaben bitte zuerst auf den PC kopieren."
    if not src.is_file():
        return f"„{src.name}“ wurde nicht gefunden."
    if src.stat().st_size > MAX_BYTES:
        return f"„{src.name}“ ist größer als {MAX_BYTES // 1024 ** 2} MB."
    return ""


def _safe_name(name: str) -> str:
    stem, suffix = os.path.splitext(name)
    stem = re.sub(r"[^\w\-. ]", "_", stem).strip(" .")[:80] or "datei"
    return stem + suffix.lower()


def add_files(con: sqlite3.Connection, customer_id: int, paths: list[str | Path]) -> tuple[list[int], list[str]]:
    """Dateien übernehmen. Rückgabe (neue IDs, Hinweise zu nicht übernommenen Dateien).
    Eine Datei, die beim Kunden schon liegt (gleicher Inhalt), wird nicht doppelt abgelegt."""
    if not con.execute("SELECT 1 FROM customer WHERE id=?", (customer_id,)).fetchone():
        raise ValueError("Kunde nicht gefunden.")
    ids, problems = [], []
    for p in paths:
        src = Path(p)
        problem = check_file(src)
        if problem:
            problems.append(problem)
            continue
        data = src.read_bytes()
        h = hashlib.sha256(data).hexdigest()
        if con.execute("SELECT 1 FROM customer_file WHERE customer_id=? AND sha256=?", (customer_id, h)).fetchone():
            problems.append(f"„{src.name}“ ist bei diesem Kunden schon vorhanden.")
            continue
        target_dir = customer_dir(customer_id)
        target_dir.mkdir(parents=True, exist_ok=True)
        target = target_dir / f"{date.today():%Y%m%d}_{h[:8]}_{_safe_name(src.name)}"
        if not target.exists():
            target.write_bytes(data)
            try:
                target.chmod(stat.S_IREAD)      # wie das übrige Archiv schreibgeschützt
            except OSError:
                pass
        with transaction(con):
            cur = con.execute("INSERT INTO customer_file(customer_id, name, path, sha256, size) VALUES (?,?,?,?,?)",
                              (customer_id, src.name, str(target), h, len(data)))
            audit.log(con, "add", "customer_file", cur.lastrowid,
                      {"customer_id": customer_id, "name": src.name, "sha256": h})
        ids.append(cur.lastrowid)
    return ids, problems


def list_files(con: sqlite3.Connection, customer_id: int) -> list[dict]:
    return [dict(r) for r in con.execute("SELECT * FROM customer_file WHERE customer_id=? ORDER BY added_at DESC, id DESC",
                                         (customer_id,))]


def get_file(con: sqlite3.Connection, file_id: int) -> dict | None:
    row = con.execute("SELECT * FROM customer_file WHERE id=?", (file_id,)).fetchone()
    return dict(row) if row else None


def file_path(row: dict) -> Path | None:
    return config.resolve_stored_path(row.get("path"))


def remove_file(con: sqlite3.Connection, file_id: int) -> None:
    """Eintrag und abgelegte Datei entfernen (die Datei nur, wenn kein anderer Eintrag auf sie zeigt)."""
    row = get_file(con, file_id)
    if not row:
        return
    with transaction(con):
        con.execute("DELETE FROM customer_file WHERE id=?", (file_id,))
        audit.log(con, "delete", "customer_file", file_id,
                  {"customer_id": row["customer_id"], "name": row["name"], "sha256": row["sha256"]})
    if con.execute("SELECT 1 FROM customer_file WHERE path=?", (row["path"],)).fetchone():
        return
    p = file_path(row)
    if p and p.is_file() and p.resolve().is_relative_to(config.archive_dir().resolve() / "kunden"):
        try:
            p.chmod(stat.S_IREAD | stat.S_IWRITE)
            p.unlink()
        except OSError:
            pass    # z.B. noch im Bildbetrachter geöffnet: Datei bleibt liegen, der Eintrag ist entfernt


def size_text(size: int) -> str:
    if size >= 1024 ** 2:
        return f"{size / 1024 ** 2:.1f} MB".replace(".", ",")
    return f"{max(size // 1024, 1)} KB"

