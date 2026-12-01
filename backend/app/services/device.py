from datetime import datetime, timedelta, timezone

from app.repositories import telemetry as telemetry_repo
from app.schemas.device import DeviceStatus

ONLINE_WINDOW = timedelta(minutes=5)


def list_devices():
    now = datetime.now(timezone.utc)
    result = []
    for row in telemetry_repo.get_all_devices():
        last_seen = datetime.fromisoformat(row["timestamp"])
        status = "online" if now - last_seen <= ONLINE_WINDOW else "offline"
        result.append(DeviceStatus(
            device_id=row["device_id"],
            status=status,
            last_seen=last_seen,
            last_telemetry={
                "water_temp": row["water_temp"],
                "water_pH": row["water_pH"],
                "water_level": row["water_level"],
            },
        ))
    return result


def get_device(device_id: str):
    rows = telemetry_repo.get_recent_by_device(device_id, limit=1)
    if not rows:
        return None
    row = rows[0]
    now = datetime.now(timezone.utc)
    last_seen = datetime.fromisoformat(row["timestamp"])
    return DeviceStatus(
        device_id=row["device_id"],
        status="online" if now - last_seen <= ONLINE_WINDOW else "offline",
        last_seen=last_seen,
        last_telemetry={
            "water_temp": row["water_temp"],
            "water_pH": row["water_pH"],
            "water_level": row["water_level"],
        },
    )
