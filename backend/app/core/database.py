"""SQLAlchemy database engine, session management, and initialization."""

from collections.abc import Generator
from pathlib import Path

from sqlalchemy import Engine, create_engine, event
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import get_settings


class Base(DeclarativeBase):
    """Declarative base for all SQLAlchemy ORM models."""


def _ensure_sqlite_dir(database_url: str) -> None:
    """Create parent directory for file-backed SQLite databases."""
    if not database_url.startswith("sqlite:///"):
        return
    raw_path = database_url.replace("sqlite:///", "", 1)
    if raw_path in ("", ":memory:"):
        return
    db_path = Path(raw_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)


def build_engine(database_url: str | None = None) -> Engine:
    """Construct a SQLAlchemy engine configured for SQLite or future Postgres."""
    url = database_url or get_settings().database_url
    _ensure_sqlite_dir(url)
    is_sqlite = url.startswith("sqlite")
    connect_args = {"check_same_thread": False} if is_sqlite else {}

    engine = create_engine(
        url,
        connect_args=connect_args,
        future=True,
        pool_pre_ping=not is_sqlite,
    )

    if is_sqlite:
        @event.listens_for(engine, "connect")
        def _set_sqlite_pragma(dbapi_connection, _connection_record) -> None:
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()

    return engine


engine = build_engine()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, future=True)


def get_db() -> Generator[Session, None, None]:
    """FastAPI dependency yielding a scoped database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db(target_engine: Engine | None = None, seed: bool | None = None) -> None:
    """Create tables and optionally seed fictional sample data idempotently."""
    # Import ORM models so metadata registers every table before create_all
    from app.models import db_models  # noqa: F401
    from app.db.seed import seed_sample_database

    settings = get_settings()
    active_engine = target_engine or engine

    # Only run DDL schema creation if allowed by settings (prevented in production)
    if settings.auto_create_schema:
        Base.metadata.create_all(bind=active_engine)

    should_seed = settings.seed_sample_data if seed is None else seed
    # Secondary guard: Never seed sample data into a production environment
    if should_seed and settings.app_env.lower() != "production":
        factory = sessionmaker(autocommit=False, autoflush=False, bind=active_engine, future=True)
        with factory() as session:
            seed_sample_database(session)
