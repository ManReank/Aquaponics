from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "Aquaponics Backend"
    APP_VERSION: str = "1.0.0"

    DATABASE_PATH: str = "../data/aquaponics.db"
    ML_PATH: str = "../ml"

    MQTT_HOST: str = "127.0.0.1"
    MQTT_PORT: int = 1883
    MQTT_TOPIC: str = "aquaponics/+/telemetry"
    MQTT_CLIENT_ID: str = "aquaponics-backend"

    PREDICTION_ENABLED: bool = True

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
