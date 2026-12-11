"""Datensicherung: jetzt sichern, vorhandene Sicherungen, Rücksicherung und Speicherorte (Reiter in den Einstellungen)."""
from __future__ import annotations

from datetime import datetime
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QApplication, QFileDialog, QGroupBox, QInputDialog, QLabel, QLineEdit, QListWidget,
                               QMessageBox, QVBoxLayout, QWidget)

from app import config
from app.db.database import get_setting
from app.services import backup, backup_crypto
from app.ui.common import Ctx, button, confirm, error, hbox, open_file, run_with_progress


class BackupPanel(QWidget):
    """before_action() -> bool wird vor Sichern/Wiederherstellen gefragt (z.B. „erst speichern“)."""

    def __init__(self, ctx: Ctx, restart_cb, before_action=None):
        super().__init__()
        self.ctx, self.restart_cb = ctx, restart_cb
        self.before_action = before_action or (lambda: True)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        g3 = QGroupBox("Sicherungen")
        l3 = QVBoxLayout(g3)
        self.backup_info = QLabel()
        l3.addWidget(self.backup_info)
        l3.addLayout(hbox(button("Jetzt sichern", self.do_backup, primary=True), button("Sicherungsordner öffnen", self.open_dir),
                          button("Aus Sicherung wiederherstellen …", self.restore, danger=True), None))
        self.backups = QListWidget()
        self.backups.setMaximumHeight(160)
        l3.addWidget(self.backups)
        lay.addWidget(g3)

        g4 = QGroupBox("Speicherorte")
        l4 = QVBoxLayout(g4)
        l4.addWidget(QLabel(f"Datenbank (lokal): {config.db_path()}"))
        l4.addWidget(QLabel(f"Belegarchiv: {config.archive_dir()}"))
        l4.addLayout(hbox(button("Archivordner öffnen", lambda: open_file(config.archive_dir())), None))
        lay.addWidget(g4)
        ctx.listeners.append(self.reload)
        self.reload()

    def reload(self, *_):
        last = get_setting(self.ctx.con, "backup.last")
        self.backup_info.setText(f"Sicherungsordner: {get_setting(self.ctx.con, 'backup.dir')}<br>"
                                 f"Letzte Sicherung: {datetime.fromisoformat(last).strftime('%d.%m.%Y %H:%M') if last else 'noch keine'}")
        self.backups.clear()
        try:
            for p in backup.list_backups(self.ctx.con)[:30]:
                self.backups.addItem(p.name)
        except OSError:
            pass
        if not self.backups.count():
            self.backups.addItem("Noch keine Sicherung in diesem Ordner. Sie entsteht automatisch beim Beenden des "
                                 "Programms (einmal täglich) oder mit „Jetzt sichern“.")
            self.backups.item(0).setFlags(Qt.NoItemFlags)

    def do_backup(self):
        if not self.before_action():
            return
        try:
            p = run_with_progress(self, "Datensicherung", "Die Daten werden gesichert …",
                                  backup.create_backup_own_connection)
        except Exception as e:  # noqa: BLE001
            error(self, "Sicherung fehlgeschlagen", e)
            return
        self.reload()
        QMessageBox.information(self, "Sicherung", backup.fallback_notice(self.ctx.con, p) or f"Sicherung erstellt:\n{p}")

    def open_dir(self):
        open_file(backup.backup_dir(self.ctx.con))

    def restore(self):
        if not self.before_action():
            return
        path, _ = QFileDialog.getOpenFileName(self, "Sicherung wählen", str(backup.backup_dir(self.ctx.con)),
                                              "Sicherung (*.zip *.enc)")
        if not path:
            return
        plain, temporary = Path(path), False
        try:
            if backup_crypto.is_encrypted(path):
                plain, temporary = self._decrypt(Path(path)), True
                if plain is None:
                    return
            backup.check_backup(plain)
        except ValueError as e:
            if temporary:
                plain.unlink(missing_ok=True)
            QMessageBox.warning(self, "Wiederherstellen", str(e))
            return
        if not confirm(self, "Wiederherstellen",
                       "Der aktuelle Datenstand wird durch die Sicherung ersetzt (eine Kopie des aktuellen Stands "
                       "wird im Datenverzeichnis aufbewahrt).\n\nFortfahren?"):
            if temporary:
                plain.unlink(missing_ok=True)
            return
        self.restart_cb(lambda: backup.restore_backup(plain, delete_after=temporary))

    def _decrypt(self, path: Path) -> Path | None:
        """Verschlüsselte Sicherung: erst das eingestellte Passwort versuchen, sonst danach fragen."""
        password = backup.password(self.ctx.con)
        while True:
            try:
                QApplication.setOverrideCursor(Qt.WaitCursor)
                try:
                    return backup.decrypt_for_restore(path, password)
                finally:
                    QApplication.restoreOverrideCursor()
            except backup_crypto.WrongPassword:
                password, ok = QInputDialog.getText(self, "Verschlüsselte Sicherung",
                                                    "Passwort dieser Sicherung:", QLineEdit.Password)
                if not ok:
                    return None
