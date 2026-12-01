import logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.config import settings
from app.core.database import init_database
from app.api.routes import health, telemetry
from app.mqtt.subscriber import start_mqtt
from app.api.routes import health, telemetry, predictions, devices, stats

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_database()

    mqtt_client = start_mqtt()
    app.state.mqtt_client = mqtt_client

    yield

    mqtt_client.disconnect()
    mqtt_client.loop_stop()


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    lifespan=lifespan,
)
app.include_router(health.router, prefix="/api/v1")
app.include_router(telemetry.router, prefix="/api/v1")
app.include_router(predictions.router, prefix="/api/v1")
app.include_router(devices.router, prefix="/api/v1")
app.include_router(stats.router, prefix="/api/v1")
