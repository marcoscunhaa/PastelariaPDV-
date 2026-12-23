import os
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

def data_dir() -> Path:
    """No código-fonte usa ./data; no executável, uma pasta fixa do usuário."""
    if getattr(sys, "frozen", False):
        # O .exe é descompactado numa pasta temporária, apagada ao fechar.
        root = os.environ.get("LOCALAPPDATA") or str(Path.home())
        return Path(root) / "PastelariaPDV"
    return BASE_DIR / "data"

DATA_DIR = data_dir()
DB_PATH = DATA_DIR / "pastelaria.db"
DATABASE_URL = f"sqlite:///{DB_PATH.as_posix()}"
APP_NAME = "Pastelaria PDV"
