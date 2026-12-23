"""Cópia em pastelaria.sql: lida ao abrir o sistema e regravada a cada alteração.

O SQLite (.db) continua fazendo as transações. O arquivo .sql.sha256 guarda a
assinatura do último .sql gravado pelo sistema: se o .sql for diferente (backup
restaurado ou trazido de outro computador), o banco é reconstruído a partir dele.
"""
import hashlib
import logging
import os
import sqlite3
from contextlib import closing
from app.config import DB_PATH, SQL_PATH

MARKER = SQL_PATH.with_name(SQL_PATH.name + ".sha256")
PREVIOUS = DB_PATH.with_name(DB_PATH.name + ".anterior")

def _write_atomic(path, content: bytes):
    """Grava num arquivo temporário e troca de uma vez, para nunca deixar pela metade."""
    temp = path.with_name(f"{path.name}.{os.getpid()}.tmp")
    with open(temp, "wb") as file:
        file.write(content); file.flush(); os.fsync(file.fileno())
    os.replace(temp, path)

def export_sql():
    with closing(sqlite3.connect(DB_PATH)) as db:
        content = ("\n".join(db.iterdump()) + "\n").encode("utf-8")
    _write_atomic(SQL_PATH, content)
    _write_atomic(MARKER, hashlib.sha256(content).hexdigest().encode())

def restore_if_changed():
    """Reconstrói o banco se o .sql não for o que o sistema gravou por último."""
    if not SQL_PATH.exists(): return
    content = SQL_PATH.read_bytes()
    known = MARKER.read_text().strip() if MARKER.exists() else ""
    if DB_PATH.exists() and hashlib.sha256(content).hexdigest() == known: return

    temp = DB_PATH.with_name(DB_PATH.name + ".restaurando")
    temp.unlink(missing_ok=True)
    try:
        script = content.decode("utf-8-sig")
        if not script.rstrip().endswith("COMMIT;"): raise ValueError("arquivo incompleto")
        with closing(sqlite3.connect(temp)) as db:
            db.executescript(script)
            db.execute("SELECT id, username, password_hash FROM users LIMIT 1")
    except (ValueError, sqlite3.Error) as error:
        temp.unlink(missing_ok=True)
        raise RuntimeError(f"Não foi possível ler o backup:\n{SQL_PATH}\n\n{error}\n\n"
                           "Nenhum arquivo foi alterado.") from error

    if DB_PATH.exists():  # guarda o banco atual antes de substituir
        with closing(sqlite3.connect(DB_PATH)) as old, closing(sqlite3.connect(PREVIOUS)) as copy:
            old.backup(copy)
    for suffix in ("-wal", "-shm"):
        DB_PATH.with_name(DB_PATH.name + suffix).unlink(missing_ok=True)
    os.replace(temp, DB_PATH)

def export_after_commit(_session=None):
    """Uma falha no backup não desfaz a operação já salva no banco."""
    try:
        export_sql()
    except (OSError, sqlite3.Error):
        logging.exception("Falha ao gravar %s", SQL_PATH)
        from PySide6.QtWidgets import QApplication, QMessageBox
        if QApplication.instance():
            QMessageBox.warning(None, "Backup não atualizado",
                "A operação foi salva, mas o arquivo de backup não pôde ser gravado.\n"
                f"Verifique se há espaço e permissão em:\n{SQL_PATH}")
