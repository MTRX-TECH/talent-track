"""
MTRX Animation Studio - Database Engine & Connection
Configures SQLite with WAL, foreign keys, and 15s busy timeout.
"""

from pathlib import Path
from typing import Union
from sqlalchemy import create_engine, event
from sqlalchemy.orm import declarative_base, sessionmaker
from app.config import settings

SQLITE_PATH = Path("C:/mtrx-studio/db/studio.db")

engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False, "timeout": 15},
    echo=False
)

# Enforce WAL mode, Foreign Keys, and Busy Timeout on every SQLite connection
@event.listens_for(engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA journal_mode = WAL;")
    cursor.execute("PRAGMA foreign_keys = ON;")
    cursor.execute("PRAGMA synchronous = NORMAL;")
    cursor.execute(f"PRAGMA busy_timeout = {settings.SQLITE_BUSY_TIMEOUT_MS};")
    cursor.close()

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def backup_database(backup_dir: Union[Path, str] = "C:/mtrx-studio/backups") -> Path:
    """
    Performs an atomic online SQLite backup to a secondary location using native backup API.
    Safe to execute during concurrent WAL writes without locking the database.
    """
    import sqlite3
    from datetime import datetime
    p_dir = Path(backup_dir)
    p_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    target_path = p_dir / f"studio_backup_{timestamp}.db"

    src_conn = sqlite3.connect(str(SQLITE_PATH))
    dst_conn = sqlite3.connect(str(target_path))
    try:
        src_conn.backup(dst_conn)
    finally:
        dst_conn.close()
        src_conn.close()
    return target_path
