import sqlite3
from app.config import settings
from app.logging_utils import logger
import os

def get_connection():
    """
    Returns a SQLite connection.
    Works on Windows and Linux.
    """
    db_url = settings.DATABASE_URL

    if not db_url.startswith("sqlite:///"):
        raise ValueError("Only sqlite:/// URLs are supported")

    # Remove sqlite:/// prefix
    db_path = db_url.replace("sqlite:///", "", 1)

    # Ensure directory exists
    db_dir = os.path.dirname(db_path)
    if db_dir and not os.path.exists(db_dir):
        os.makedirs(db_dir, exist_ok=True)

    return sqlite3.connect(db_path, check_same_thread=False)
def init_db():
    """
    Create messages table if it doesn't exist.
    """
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS messages (
            message_id TEXT PRIMARY KEY,
            from_msisdn TEXT NOT NULL,
            to_msisdn TEXT NOT NULL,
            ts TEXT NOT NULL,
            text TEXT,
            created_at TEXT NOT NULL
        );
        """
    )

    conn.commit()
    conn.close()

    logger.info("db_initialized")
