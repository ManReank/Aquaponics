from datetime import datetime
from typing import Literal

from pydantic import BaseModel


class PredictionValues(BaseModel):
    water_temp: float
    water_pH: float


class PredictionResponse(BaseModel):
    status: Literal["available", "unavailable"]
    model_version: str | None = None
    horizon_minutes: int = 60
    generated_at: datetime | None = None
    target_at: datetime | None = None
    input_cutoff_at: datetime | None = None
    predictions: PredictionValues | None = None
    message: str | None = None
