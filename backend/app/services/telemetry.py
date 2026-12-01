import logging

from app.core.config import settings
from app.repositories import telemetry as telemetry_repo
from app.schemas.telemetry import TelemetryInput

logger = logging.getLogger(__name__)


def ingest_telemetry(data: TelemetryInput) -> bool:
    inserted = telemetry_repo.save_telemetry(data)
    if not inserted:
        logger.info("Duplicate telemetry: %s", data.device_id)
        return False

    if settings.PREDICTION_ENABLED:
        try:
            from app.services import prediction as pred_service
            pred_service.generate_prediction_for_device(data.device_id)
        except Exception:
            logger.exception("Prediction pipeline failed for %s", data.device_id)

    return True
