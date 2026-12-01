import logging
from datetime import datetime, timedelta, timezone
from pathlib import Path
import sys

import pandas as pd

from app.core.config import settings
from app.repositories import prediction, telemetry
from app.schemas.prediction import PredictionResponse, PredictionValues

logger = logging.getLogger(__name__)

_ml_predict_fn = None
MIN_HISTORY = 30
HORIZON_MINUTES = 60
GAP_TOLERANCE_SECONDS = (55, 65)


def _get_ml_predict():
    global _ml_predict_fn
    if _ml_predict_fn is None:
        ml_dir = Path(settings.ML_PATH).resolve()
        if str(ml_dir) not in sys.path:
            sys.path.insert(0, str(ml_dir))
        from predict import predict as fn
        _ml_predict_fn = fn
    return _ml_predict_fn

_model_version_cache = None


def _get_model_version() -> str:
    global _model_version_cache
    if _model_version_cache is None:
        import json
        meta_path = Path(settings.ML_PATH).resolve() / "metadata.json"
        with open(meta_path) as f:
            _model_version_cache = json.load(f)["model_version"]
    return _model_version_cache

def _build_features(rows_asc: list[dict]) -> pd.DataFrame:
    df = pd.DataFrame(rows_asc)
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)
    df = df.sort_values("timestamp").reset_index(drop=True)

    deltas = df["timestamp"].diff().dt.total_seconds().dropna()
    lo, hi = GAP_TOLERANCE_SECONDS
    bad = deltas[(deltas < lo) | (deltas > hi)]
    if not bad.empty:
        raise ValueError(f"Non-contiguous gaps: {bad.tolist()}")

    last, prev = df.iloc[-1], df.iloc[-2]
    wt, wp = df["water_temp"], df["water_pH"]

    feats = {
        "water_temp_lag_0": float(last["water_temp"]),
        "water_temp_lag_1": float(prev["water_temp"]),
        "water_pH_lag_0": float(last["water_pH"]),
        "water_pH_lag_1": float(prev["water_pH"]),
        "water_temp_mean_5": float(wt.tail(5).mean()),
        "water_temp_mean_15": float(wt.tail(15).mean()),
        "water_temp_mean_30": float(wt.tail(30).mean()),
        "water_pH_mean_5": float(wp.tail(5).mean()),
        "water_pH_mean_15": float(wp.tail(15).mean()),
        "water_pH_mean_30": float(wp.tail(30).mean()),
        "water_pH_std_15": float(wp.tail(15).std()),
        "minute_of_hour": int(last["timestamp"].minute),
        "hour": int(last["timestamp"].hour),
    }
    return pd.DataFrame([feats])


def generate_prediction_for_device(device_id: str):
    rows = telemetry.get_recent_by_device(device_id, limit=MIN_HISTORY)
    if len(rows) < MIN_HISTORY:
        logger.info("Skip prediction %s: %d/%d rows", device_id, len(rows), MIN_HISTORY)
        return None

    try:
        features_df = _build_features(list(reversed(rows)))
    except ValueError as exc:
        logger.warning("Skip prediction %s: %s", device_id, exc)
        return None

    try:
        result = _get_ml_predict()(features_df)
    except Exception:
        logger.exception("ML predict failed for %s", device_id)
        return None

    latest_ts = datetime.fromisoformat(rows[0]["timestamp"])
    if latest_ts.tzinfo is None:
        latest_ts = latest_ts.replace(tzinfo=timezone.utc)

    prediction.save_prediction(
        model_version=_get_model_version(),
        generated_at=datetime.now(timezone.utc),
        target_at=latest_ts + timedelta(minutes=HORIZON_MINUTES),
        horizon_minutes=HORIZON_MINUTES,
        water_temp=result["water_temp"],
        water_pH=result["water_pH"],
        input_cutoff_at=latest_ts,
    )
    logger.info(
        "Prediction %s → temp=%.3f pH=%.3f (target=%s)",
        device_id, result["water_temp"], result["water_pH"],
        (latest_ts + timedelta(minutes=HORIZON_MINUTES)).isoformat(),
    )
    return result
# --- fungsi lama tetap ---

def _build_prediction_response(row):
    return PredictionResponse(
        status="available",
        model_version=row["model_version"],
        generated_at=row["generated_at"],
        target_at=row["target_at"],
        horizon_minutes=row["horizon_minutes"],
        input_cutoff_at=row["input_cutoff_at"],
        predictions=PredictionValues(
            water_temp=row["water_temp"],
            water_pH=row["water_pH"],
        ),
    )


def get_latest_prediction():
    row = prediction.get_latest_prediction()
    if row is None:
        return PredictionResponse(
            status="unavailable",
            horizon_minutes=HORIZON_MINUTES,
            message="Prediction not available yet",
        )
    return _build_prediction_response(row)


def get_prediction_history(limit=100):
    return [_build_prediction_response(r) for r in prediction.get_prediction_history(limit)]
