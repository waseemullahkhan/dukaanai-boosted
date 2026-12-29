"""Environment-based application configuration."""

from functools import lru_cache
from typing import List

from pydantic import field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Typed application settings loaded from environment variables or .env file."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str = "DukaanBoost AI API"
    app_version: str = "0.2.0"
    app_env: str = "development"
    debug: bool = True

    host: str = "0.0.0.0"
    port: int = 8000
    api_prefix: str = "/api"

    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    use_mock_data: bool = True

    # Local SQLite by default; swap to PostgreSQL (e.g. Cloud SQL) via env var
    database_url: str = "sqlite:///./data/dukaanboost.db"
    seed_sample_data: bool = True
    auto_create_schema: bool = True
    
    ai_provider: str = "mock"
    google_cloud_project: str | None = None
    google_cloud_location: str | None = None
    vertex_ai_location: str = "global"
    vertex_ai_model: str = "gemini-3.5-flash"

    # PostgreSQL / Cloud SQL Production specific config
    db_pass: str | None = None
    cloud_sql_connection_name: str | None = None
    db_user: str = "dukaanboost_app"
    db_name: str = "dukaanboost"

    @field_validator("api_prefix")
    @classmethod
    def normalize_api_prefix(cls, value: str) -> str:
        cleaned = value.strip().rstrip("/")
        if cleaned and not cleaned.startswith("/"):
            return f"/{cleaned}"
        return cleaned or "/api"

    @model_validator(mode="after")
    def validate_production_db(self):
        if self.app_env.lower() == "production":
            # Production databases should never automatically create schemas or seed dummy data.
            self.seed_sample_data = False
            self.auto_create_schema = False

            # Ensure we do not fall back to SQLite in production
            is_sqlite_fallback = not self.database_url or self.database_url.startswith("sqlite")
            
            if is_sqlite_fallback:
                if self.db_pass and self.cloud_sql_connection_name:
                    from sqlalchemy.engine import URL
                    # Build secure Cloud SQL URL using Unix sockets mapped by Cloud Run
                    secure_url = URL.create(
                        drivername="postgresql+psycopg2",
                        username=self.db_user,
                        password=self.db_pass,
                        query={"host": f"/cloudsql/{self.cloud_sql_connection_name}"},
                        database=self.db_name,
                    )
                    self.database_url = secure_url.render_as_string(hide_password=False)
                else:
                    raise ValueError("Production environment requires an explicit PostgreSQL DATABASE_URL or Cloud SQL credentials (DB_PASS and CLOUD_SQL_CONNECTION_NAME). Silent fallback to SQLite is forbidden.")
        return self

    @property
    def cors_origin_list(self) -> List[str]:
        """Parse comma-separated CORS origins into a clean list."""
        origins = [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]
        return origins or ["http://localhost:5173"]

    @property
    def is_sqlite(self) -> bool:
        return self.database_url.startswith("sqlite")


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached settings instance."""
    return Settings()

