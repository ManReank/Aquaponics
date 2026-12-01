from datetime import datetime
from typing import Literal

from pydantic import BaseModel


class DeviceStatus(BaseModel):
    device_id: str
    status: Literal["online", "offline"]
    last_seen: datetime
    last_telemetry: dict | None = None
