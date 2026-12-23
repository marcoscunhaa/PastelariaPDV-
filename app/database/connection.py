from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from app.config import DATA_DIR, DATABASE_URL
from app.database.backup import export_after_commit, export_sql, restore_if_changed

DATA_DIR.mkdir(parents=True, exist_ok=True)
engine = create_engine(DATABASE_URL, echo=False, future=True)

@event.listens_for(engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.execute("PRAGMA journal_mode=WAL")
    cursor.close()

class Base(DeclarativeBase):
    pass

SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
# Toda alteração confirmada atualiza o pastelaria.sql.
event.listen(SessionLocal, "after_commit", export_after_commit)

def init_db():
    from app.database import models  # noqa: F401
    restore_if_changed()
    Base.metadata.create_all(bind=engine)
    export_sql()
