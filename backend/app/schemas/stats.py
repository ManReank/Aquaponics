from datetime import datetime

from pydantic import BaseModel


class StatsSummary(BaseModel):
    window_hours: int
    telemetry_count: int
    avg_water_temp: float | None = None
    min_water_temp: float | None = None
    max_water_temp: float | None = None
    avg_water_pH: float | None = None
    min_water_pH: float | None = None
    max_water_pH: float | None = None
    avg_water_level: float | None = None
    last_updated: datetime | None = None
