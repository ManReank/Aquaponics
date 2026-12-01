from fastapi import APIRouter, HTTPException, Query

from app.repositories import telemetry

router = APIRouter(prefix="/telemetry", tags=["Telemetry"])


@router.get("/latest")
def latest_telemetry():
    data = telemetry.get_latest_telemetry()

    if data is None:
        raise HTTPException(
            status_code=404,
            detail="No telemetry data available"
        )

    return data


@router.get("/history")
def telemetry_history(
    limit: int = Query(default=100, ge=1, le=1000)
):
    return telemetry.get_telemetry_history(limit)
