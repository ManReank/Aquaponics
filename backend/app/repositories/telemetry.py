from datetime import timedelta

from app.core.database import get_connection


def save_telemetry(data) -> bool:
    with get_connection() as conn:
        # Truncate ke menit untuk konsistensi gap detection
        insert_ts = data.timestamp.replace(second=0, microsecond=0)
        start = insert_ts
        end = start + timedelta(minutes=1)

        dup = conn.execute(
            "SELECT 1 FROM telemetry WHERE device_id=? AND timestamp>=? AND timestamp<? LIMIT 1",
            (data.device_id, start.isoformat(), end.isoformat()),
        ).fetchone()
        if dup:
            return False

        conn.execute(
            """
            INSERT INTO telemetry (device_id, timestamp, water_temp, water_pH, water_level)
            VALUES (?, ?, ?, ?, ?)
            """,
            (data.device_id, insert_ts.isoformat(),
             data.water_temp, data.water_pH, data.water_level),
        )
        return True

def get_latest_telemetry():
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM telemetry ORDER BY timestamp DESC, id DESC LIMIT 1"
        ).fetchone()
    return dict(row) if row else None


def get_telemetry_history(limit=100):
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM telemetry ORDER BY timestamp DESC, id DESC LIMIT ?",
            (limit,),
        ).fetchall()
    return [dict(r) for r in reversed(rows)]


def get_recent_by_device(device_id, limit=2):
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM telemetry WHERE device_id=? ORDER BY timestamp DESC, id DESC LIMIT ?",
            (device_id, limit),
        ).fetchall()
    return [dict(r) for r in rows]


def get_all_devices():
    """Satu baris per device_id dengan timestamp terbaru."""
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT t.* FROM telemetry t
            INNER JOIN (
                SELECT device_id, MAX(timestamp) AS mx
                FROM telemetry GROUP BY device_id
            ) m ON t.device_id = m.device_id AND t.timestamp = m.mx
            GROUP BY t.device_id
            ORDER BY t.timestamp DESC
            """
        ).fetchall()
    return [dict(r) for r in rows]
