import pytest
from pathlib import Path
from sqlalchemy.orm import sessionmaker
from app.core.database import build_engine, init_db, Base

@pytest.fixture
def db_session(tmp_path: Path):
    db_file = tmp_path / "test_models.db"
    test_engine = build_engine(f"sqlite:///{db_file.as_posix()}")
    Base.metadata.create_all(bind=test_engine)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine, future=True)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        test_engine.dispose()
