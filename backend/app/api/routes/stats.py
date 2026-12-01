from fastapi import APIRouter, Query

from app.repositories import stats as stats_repo
from app.schemas.stats import StatsSummary

router = APIRouter(prefix="/stats", tags=["Stats"])


@router.get("/summary", response_model=StatsSummary)
def summary(window_hours: int = Query(default=24, ge=1, le=168)):
    row = stats_repo.get_summary(window_hours)
    return StatsSummary(
        window_hours=window_hours,
        telemetry_count=row["n"] or 0,
        avg_water_temp=row["avg_t"],
        min_water_temp=row["min_t"],
        max_water_temp=row["max_t"],
        avg_water_pH=row["avg_p"],
        min_water_pH=row["min_p"],
        max_water_pH=row["max_p"],
        avg_water_level=row["avg_l"],
        last_updated=row["last_updated"],
    )
