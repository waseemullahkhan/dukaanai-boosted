import os
import pytest
from unittest.mock import patch, MagicMock

# Clear lru_cache for settings to test cleanly between runs
import app.core.config
from app.core.config import Settings
from app.core.database import build_engine, init_db

@pytest.fixture(autouse=True)
def reset_settings_cache():
    app.core.config.get_settings.cache_clear()
    yield
    app.core.config.get_settings.cache_clear()

def test_development_sqlite_config():
    """1. Development SQLite configuration."""
    settings = Settings(_env_file=None, app_env="development", database_url="sqlite:///:memory:")
    assert settings.is_sqlite is True
    assert settings.auto_create_schema is True

def test_development_postgresql_config():
    """2. Development PostgreSQL configuration."""
    settings = Settings(_env_file=None, app_env="development", database_url="postgresql+psycopg2://u:p@localhost/db")
    assert settings.is_sqlite is False
    assert settings.auto_create_schema is True

def test_production_valid_pg_config():
    """3. Production with valid PostgreSQL DATABASE_URL."""
    settings = Settings(_env_file=None, app_env="production", database_url="postgresql+psycopg2://u:p@localhost/db")
    assert settings.is_sqlite is False
    assert settings.auto_create_schema is False
    assert settings.seed_sample_data is False

def test_production_sqlite_fallback_fails():
    """5. Production with invalid DATABASE_URL (sqlite forbidden)."""
    with pytest.raises(ValueError, match="Cloud SQL credentials"):
        Settings(_env_file=None, app_env="production", database_url="sqlite:///./data.db")

def test_production_missing_url_fails():
    """4. Production with missing DATABASE_URL."""
    with patch.dict(os.environ, {"APP_ENV": "production"}):
        with pytest.raises(ValueError, match="explicit PostgreSQL DATABASE_URL or Cloud SQL credentials"):
            Settings(_env_file=None)

def test_production_cloud_sql_socket_generation():
    """New test: Production dynamic Cloud SQL socket generation."""
    with patch.dict(os.environ, {
        "APP_ENV": "production",
        "DB_PASS": "my_secret_pass",
        "CLOUD_SQL_CONNECTION_NAME": "project:region:instance"
    }):
        settings = Settings(_env_file=None)
        assert settings.is_sqlite is False
        assert "postgresql+psycopg2://dukaanboost_app:my_secret_pass@/dukaanboost?host=%2Fcloudsql%2Fproject%3Aregion%3Ainstance" in settings.database_url


@patch("app.core.database.Base.metadata.create_all")
def test_production_startup_does_not_create_all(mock_create_all):
    """6. Production startup does not execute create_all()."""
    settings = Settings(_env_file=None, app_env="production", database_url="postgresql+psycopg2://u:p@localhost/db")
    with patch("app.core.database.get_settings", return_value=settings):
        engine = build_engine("postgresql+psycopg2://u:p@localhost/db")
        init_db(target_engine=engine)
        mock_create_all.assert_not_called()

@patch("app.db.seed.seed_sample_database")
@patch("app.core.database.Base.metadata.create_all")
def test_production_startup_does_not_seed(mock_create, mock_seed):
    """7. Production startup does not seed sample data."""
    settings = Settings(_env_file=None, app_env="production", database_url="postgresql+psycopg2://u:p@localhost/db")
    with patch("app.core.database.get_settings", return_value=settings):
        engine = build_engine("postgresql+psycopg2://u:p@localhost/db")
        # Even if someone accidentally passed seed=True explicitly, the prod guard should block it
        init_db(target_engine=engine, seed=True) 
        mock_seed.assert_not_called()

def test_postgres_engine_skips_sqlite_pragmas():
    """8. SQLite PRAGMAs are not applied to PostgreSQL."""
    engine = build_engine("postgresql+psycopg2://u:p@localhost/db")
    # In newer sqlalchemy pool.pre_ping isn't a direct attribute, but we can verify it's an instance of QueuePool and has correct dialect config.
    assert engine.dialect.name == "postgresql"
    # check_same_thread shouldn't be in the dialect connect_args for postgres
    assert 'check_same_thread' not in engine.url.query
