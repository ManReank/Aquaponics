from app.core.database import get_connection


def save_prediction(
    *,
    model_version,
    generated_at,
    target_at,
    horizon_minutes,
    water_temp,
    water_pH,
    input_cutoff_at=None,
):
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO predictions (
                model_version,
                generated_at,
                target_at,
                horizon_minutes,
                water_temp,
                water_pH,
                input_cutoff_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                model_version,
                generated_at.isoformat(),
                target_at.isoformat(),
                horizon_minutes,
                water_temp,
                water_pH,
                input_cutoff_at.isoformat() if input_cutoff_at else None,
            ),
        )


def get_latest_prediction():
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT *
            FROM predictions
            ORDER BY generated_at DESC, id DESC
            LIMIT 1
            """
        ).fetchone()

    return dict(row) if row else None


def get_prediction_history(limit=100):
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT *
            FROM predictions
            ORDER BY generated_at DESC, id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

    return [dict(row) for row in reversed(rows)]
