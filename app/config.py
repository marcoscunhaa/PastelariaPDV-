from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "pastelaria.db"
DATABASE_URL = f"sqlite:///{DB_PATH.as_posix()}"
APP_NAME = "Pastelaria PDV"
