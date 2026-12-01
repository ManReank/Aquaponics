
import sqlite3
from contextlib import contextmanager
from pathlib import Path

from app.core.config import settings


DB_PATH = Path(settings.DATABASE_PATH).resolve()


@contextmanager
def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def init_database():
    with get_connection() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS telemetry (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                device_id TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                water_temp REAL NOT NULL,
                water_pH REAL NOT NULL,
                water_level REAL NOT NULL
            );

            CREATE INDEX IF NOT EXISTS idx_telemetry_timestamp
            ON telemetry(timestamp);

            CREATE INDEX IF NOT EXISTS idx_telemetry_device_timestamp
            ON telemetry(device_id, timestamp);

            CREATE TABLE IF NOT EXISTS predictions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                model_version TEXT NOT NULL,
                generated_at TEXT NOT NULL,
                target_at TEXT NOT NULL,
                horizon_minutes INTEGER NOT NULL,
                water_temp REAL NOT NULL,
                water_pH REAL NOT NULL
            );

            CREATE INDEX IF NOT EXISTS idx_predictions_generated_at
            ON predictions(generated_at);

            CREATE INDEX IF NOT EXISTS idx_predictions_target_at
            ON predictions(target_at);
        """)

        # Migration database lama
        columns = {
            row["name"]
            for row in conn.execute(
                "PRAGMA table_info(predictions)"
            ).fetchall()
        }

        if "input_cutoff_at" not in columns:
            conn.execute("""
                ALTER TABLE predictions
                ADD COLUMN input_cutoff_at TEXT
            """)

