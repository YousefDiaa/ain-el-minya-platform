"""Application Configuration."""
from typing import List, Union
import json
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables and .env file."""

    # Core
    APP_NAME: str = "Ain El Minya API"
    APP_ENV: str = "development"
    DEBUG: bool = True
    API_V1_STR: str = "/api/v1"

    # Security & JWT
    SECRET_KEY: str = "dev_secret_key_change_in_production_min_64_hex_characters_1234567890abcdef"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # Watermark Security
    WATERMARK_SECRET: str = "ain_el_minya_watermark_secret_32char_key!"
    # 0 = no maximum age. A report captured with no connection may be uploaded
    # days later, so a signed capture stays valid however long the upload waits.
    # The capture time and coordinates are part of the HMAC-signed metadata, so
    # they still cannot be edited, moved or backdated.
    WATERMARK_MAX_AGE_MINUTES: int = 0
    # Tolerated device clock drift for a capture time in the future.
    WATERMARK_MAX_FUTURE_SKEW_SECONDS: int = 300

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres_secure_password_dev@db:5432/ain_el_minya"
    DATABASE_URL_SYNC: str = "postgresql://postgres:postgres_secure_password_dev@db:5432/ain_el_minya"

    # Redis
    REDIS_URL: str = "redis://redis:6379/0"

    # MinIO
    MINIO_ENDPOINT: str = "minio:9000"
    MINIO_PUBLIC_ENDPOINT: str = "localhost:9000"
    MINIO_ACCESS_KEY: str = "minioadmin"
    MINIO_SECRET_KEY: str = "minioadmin_secure_password_dev"
    MINIO_BUCKET: str = "ain-el-minya-reports"
    MINIO_SECURE: bool = False

    # External Integrations
    GEMINI_API_KEY: str = "mock-gemini-key"
    SMS_PROVIDER: str = "mock"
    SMS_API_KEY: str = "mock-sms-key"
    SMS_USERNAME: str = "mock-user"
    NOMINATIM_URL: str = "https://nominatim.openstreetmap.org"

    # Geographic Bounding Box (El Minya Governorate)
    MIN_LAT: float = 27.5
    MAX_LAT: float = 29.0
    MIN_LNG: float = 30.0
    MAX_LNG: float = 31.5

    # Optional demo login. When DEMO_OTP_CODE is set it is accepted ONLY for the
    # phone numbers listed in DEMO_OTP_PHONES (comma separated, E.164), never for
    # arbitrary numbers. Both default to empty, so demo login is off unless an
    # operator opts in. Never commit real values.
    DEMO_OTP_CODE: str = ""
    DEMO_OTP_PHONES: str = ""

    # CORS & Hosts
    CORS_ORIGINS: Union[List[str], str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
    ]
    ALLOWED_HOSTS: Union[List[str], str] = ["*"]

    # Feature Flags
    ALLOW_ALL_DISTRICTS: bool = False
    AI_AUTO_ROUTE: bool = True
    PUBLIC_MAP_ENABLED: bool = True
    OFFICIAL_COMPLAINT_TRACK: bool = True
    FCM_PUSH_ENABLED: bool = False
    ANALYTICS_DASHBOARD: bool = True

    @field_validator("CORS_ORIGINS", "ALLOWED_HOSTS", mode="before")
    @classmethod
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> List[str]:
        if isinstance(v, str):
            v_stripped = v.strip()
            if v_stripped.startswith("[") and v_stripped.endswith("]"):
                try:
                    return json.loads(v_stripped)
                except Exception:
                    pass
            return [i.strip() for i in v.split(",") if i.strip()]
        elif isinstance(v, list):
            return v
        return ["*"]

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=True,
    )


settings = Settings()
