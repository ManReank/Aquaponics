from fastapi import APIRouter, Query

from app.schemas.prediction import PredictionResponse
from app.services.prediction import (
    get_latest_prediction,
    get_prediction_history,
)


router = APIRouter(prefix="/predictions", tags=["Predictions"])


@router.get("/latest", response_model=PredictionResponse)
def latest_prediction():
    return get_latest_prediction()


@router.get("/history", response_model=list[PredictionResponse])
def prediction_history(
    limit: int = Query(default=100, ge=1, le=1000),
):
    return get_prediction_history(limit)
