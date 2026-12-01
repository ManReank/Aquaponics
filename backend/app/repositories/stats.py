from datetime import datetime, timedelta, timezone

from app.core.database import get_connection


def get_summary(window_hours: int = 24):
    cutoff = (datetime.now(timezone.utc) - timedelta(hours=window_hours)).isoformat()
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT COUNT(*) AS n,
                   AVG(water_temp) AS avg_t, MIN(water_temp) AS min_t, MAX(water_temp) AS max_t,
                   AVG(water_pH)  AS avg_p, MIN(water_pH)  AS min_p, MAX(water_pH)  AS max_p,
                   AVG(water_level) AS avg_l,
                   MAX(timestamp) AS last_updated
            FROM telemetry WHERE timestamp >= ?
            """,
            (cutoff,),
        ).fetchone()
    return dict(row) if row else None
