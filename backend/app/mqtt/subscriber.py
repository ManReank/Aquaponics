import json
import logging

import paho.mqtt.client as mqtt

from app.core.config import settings
from app.schemas.telemetry import TelemetryInput
from app.services.telemetry import ingest_telemetry

logger = logging.getLogger(__name__)


def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        logger.info("Connected to MQTT broker")
        client.subscribe(settings.MQTT_TOPIC)
    else:
        logger.error("MQTT connection failed: %s", reason_code)


def on_message(client, userdata, message):
    try:
        payload = json.loads(message.payload.decode("utf-8"))
        telemetry = TelemetryInput.model_validate(payload)
        ingest_telemetry(telemetry)
        logger.info("Telemetry received: device=%s", telemetry.device_id)
    except (ValueError, UnicodeDecodeError) as exc:
        logger.warning("Invalid MQTT payload: %s", exc)
    except Exception:
        logger.exception("Failed to process MQTT message")


def start_mqtt():
    client = mqtt.Client(
        callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
        client_id=settings.MQTT_CLIENT_ID,
    )
    client.on_connect = on_connect
    client.on_message = on_message
    client.connect(settings.MQTT_HOST, settings.MQTT_PORT, keepalive=60)
    client.loop_start()
    return client
