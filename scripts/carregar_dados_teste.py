"""Carrega scripts/dados_teste.sql no banco local sem apagar o que já existe."""
import sqlite3
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS.parent))

from app.config import DB_PATH
from app.database.connection import init_db
from app.services.user_service import ensure_initial_admin

def main():
    init_db()
    ensure_initial_admin()
    connection = sqlite3.connect(DB_PATH)
    try:
        connection.executescript((SCRIPTS / "dados_teste.sql").read_text(encoding="utf-8"))
    finally:
        connection.close()  # sem COMMIT, uma falha desfaz a carga inteira
    print(f"Dados de teste carregados em {DB_PATH}")

if __name__ == "__main__":
    main()
