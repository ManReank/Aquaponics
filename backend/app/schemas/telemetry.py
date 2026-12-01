from datetime import datetime, timezone

from pydantic import BaseModel, Field, field_validator


class TelemetryInput(BaseModel):
    device_id: str
    timestamp: datetime
    water_temp: float
    water_pH: float = Field(ge=0, le=14)
    water_level: float

    @field_validator("timestamp")
    @classmethod
    def normalize_timestamp(cls, value):
        if value.tzinfo is None:
            raise ValueError("Timestamp must include timezone")

        return value.astimezone(timezone.utc)


class TelemetryResponse(TelemetryInput):
    pass
