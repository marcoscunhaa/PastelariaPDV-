import os
import sys
import tempfile
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

def data_dir() -> Path:
    """Pasta data/ ao lado do projeto ou do .exe."""
    if not getattr(sys, "frozen", False):
        return BASE_DIR / "data"
    # O .exe é descompactado numa pasta temporária, então usa a pasta onde ele está.
    folder = Path(sys.executable).resolve().parent / "data"
    try:
        folder.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryFile(dir=folder):
            return folder
    except OSError:  # pasta protegida, como Arquivos de Programas
        return Path(os.environ.get("LOCALAPPDATA") or Path.home()) / "PastelariaPDV"

DATA_DIR = data_dir()
DB_PATH = DATA_DIR / "pastelaria.db"
SQL_PATH = DATA_DIR / "pastelaria.sql"
DATABASE_URL = f"sqlite:///{DB_PATH.as_posix()}"
APP_NAME = "Pastelaria PDV"

# Hora em que o dia do caixa vira. A madrugada ainda conta no expediente anterior.
DAY_START_HOUR = 6
