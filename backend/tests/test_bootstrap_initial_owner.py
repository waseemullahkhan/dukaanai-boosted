import pytest
from unittest import mock
import subprocess
import sys
import os

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Set environment before importing models
os.environ["APP_ENV"] = "testing"

from app.models.db_models import Base, BusinessProfileModel, UserBusinessMembershipModel
from app.core.database import SessionLocal, engine
import firebase_admin
from firebase_admin import auth

# Create an isolated SQLite database for testing, but mock the dialect check in the script
TEST_SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(TEST_SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="function")
def test_db():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    
    # Create fixture data
    biz = BusinessProfileModel(
        business_id="biz_test_001",
        merchant_name="Test Merchant",
        business_name="Test Business",
        industry="Retail",
        business_type="B2C",
        location="NY",
        email="test@example.com",
        is_sample_profile=True
    )
    db.add(biz)
    db.commit()
    db.refresh(biz)
    
    yield db
    
    db.close()
    Base.metadata.drop_all(bind=engine)

@pytest.fixture(autouse=True)
def mock_firebase_auth():
    with mock.patch("firebase_admin.auth.get_user") as mock_get_user:
        mock_user = mock.Mock()
        mock_user.uid = "user_123"
        mock_get_user.return_value = mock_user
        
        def side_effect(uid):
            if uid == "unknown_uid":
                raise auth.UserNotFoundError("User not found")
            m = mock.Mock()
            m.uid = uid
            return m
            
        mock_get_user.side_effect = side_effect
        yield mock_get_user



def run_script(args_list, monkeypatch, db_session, wrong_db=False):
    # We need to test the logic directly or run it via subprocess.
    # To use the fixture db, we will patch the SessionLocal and engine.dialect.name
    import scripts.bootstrap_initial_owner as bootstrap_script
    
    # Patch argv
    monkeypatch.setattr("sys.argv", ["bootstrap_initial_owner.py"] + args_list)
    
    # Patch database config to use our memory DB
    monkeypatch.setattr("scripts.bootstrap_initial_owner.SessionLocal", lambda: db_session)
    
    # Mock engine.dialect.name to bypass the PostgreSQL check
    class MockDialect:
        name = "postgresql"
    class MockEngine:
        dialect = MockDialect()
        url = mock.Mock()
        url.database = "wrong_db" if wrong_db else "dukaanboost"
    monkeypatch.setattr("scripts.bootstrap_initial_owner.engine", MockEngine())
    
    # Run and capture exceptions
    with pytest.raises(SystemExit) as e:
        bootstrap_script.main()
        
    return e.value.code

def test_dry_run_never_changes_data(test_db, monkeypatch, capsys):
    code = run_script(["--firebase-uid", "user_123"], monkeypatch, test_db)
    
    assert code is None or code == 0
    out, err = capsys.readouterr()
    assert "DRY-RUN MODE: No changes will be committed" in out
    assert "DRY-RUN: Rolled back transaction" in out
    
    # Verify no record created
    memberships = test_db.query(UserBusinessMembershipModel).all()
    assert len(memberships) == 0

def test_execute_creates_membership(test_db, monkeypatch, capsys):
    code = run_script(["--firebase-uid", "user_123", "--execute"], monkeypatch, test_db)
    
    assert code is None or code == 0
    out, err = capsys.readouterr()
    assert "EXECUTE MODE: Changes will be committed" in out
    
    memberships = test_db.query(UserBusinessMembershipModel).all()
    assert len(memberships) == 1
    assert memberships[0].firebase_uid == "user_123"
    assert memberships[0].role == "owner"

def test_idempotency_same_user(test_db, monkeypatch, capsys):
    # Add existing
    test_db.add(UserBusinessMembershipModel(firebase_uid="user_123", business_id="biz_test_001", role="owner", status="active"))
    test_db.commit()
    
    code = run_script(["--firebase-uid", "user_123", "--execute"], monkeypatch, test_db)
    
    assert code == 0
    out, err = capsys.readouterr()
    assert "SUCCESS (Idempotent): The business 'Test Business' is already owned by user_123" in out
    
    memberships = test_db.query(UserBusinessMembershipModel).all()
    assert len(memberships) == 1

def test_conflict_different_user(test_db, monkeypatch, capsys):
    # Add existing
    test_db.add(UserBusinessMembershipModel(firebase_uid="user_other", business_id="biz_test_001", role="owner", status="active"))
    test_db.commit()
    
    code = run_script(["--firebase-uid", "user_123", "--execute"], monkeypatch, test_db)
    
    assert code == 1
    out, err = capsys.readouterr()
    assert "ERROR (Conflict): The business is already owned by a different UID" in out
    
    # Unchanged
    memberships = test_db.query(UserBusinessMembershipModel).all()
    assert len(memberships) == 1
    assert memberships[0].firebase_uid == "user_other"

def test_ambiguous_businesses(test_db, monkeypatch, capsys):
    # Add a second business
    test_db.add(BusinessProfileModel(business_id="biz_test_002", merchant_name="N2", business_name="B2", industry="Retail", business_type="B2C", location="NY", email="test2@example.com", is_sample_profile=True))
    test_db.commit()
    
    code = run_script(["--firebase-uid", "user_123", "--execute"], monkeypatch, test_db)
    
    assert code == 1
    out, err = capsys.readouterr()
    assert "ERROR: Multiple (2) sample business profiles found" in out

def test_specific_business_id(test_db, monkeypatch, capsys):
    # Add a second business
    test_db.add(BusinessProfileModel(business_id="biz_test_002", merchant_name="N2", business_name="B2", industry="Retail", business_type="B2C", location="NY", email="test2@example.com", is_sample_profile=True))
    test_db.commit()
    
    code = run_script(["--firebase-uid", "user_123", "--business-id", "biz_test_002", "--execute"], monkeypatch, test_db)
    
    assert code is None or code == 0
    memberships = test_db.query(UserBusinessMembershipModel).all()
    assert len(memberships) == 1
    assert memberships[0].business_id == "biz_test_002"

def test_production_override_required(test_db, monkeypatch, capsys):
    # Patch config to simulate production
    from app.core.config import get_settings
    monkeypatch.setattr("scripts.bootstrap_initial_owner.get_settings", lambda: type('Settings', (object,), {'app_env': 'production', 'db_name': 'dukaanboost'})())
    
    code = run_script(["--firebase-uid", "user_123", "--execute"], monkeypatch, test_db)
    
    assert code == 1
    out, err = capsys.readouterr()
    assert "ERROR: Application environment is 'production'." in err
    
    # Run with override
    code2 = run_script(["--firebase-uid", "user_123", "--execute", "--production-override"], monkeypatch, test_db)
    assert code2 is None or code2 == 0

def test_unknown_firebase_uid(test_db, monkeypatch, capsys):
    code = run_script(["--firebase-uid", "unknown_uid", "--execute"], monkeypatch, test_db)
    assert code == 1
    out, err = capsys.readouterr()
    assert "does not exist in Firebase" in err

def test_unknown_business(test_db, monkeypatch, capsys):
    code = run_script(["--firebase-uid", "user_123", "--business-id", "biz_nonexistent", "--execute"], monkeypatch, test_db)
    assert code == 1
    out, err = capsys.readouterr()
    assert "ERROR: Business profile not found" in out

def test_existing_admin_conflict(test_db, monkeypatch, capsys):
    test_db.add(UserBusinessMembershipModel(firebase_uid="user_123", business_id="biz_test_001", role="admin", status="active"))
    test_db.commit()
    
    code = run_script(["--firebase-uid", "user_123", "--execute"], monkeypatch, test_db)
    assert code == 1
    out, err = capsys.readouterr()
    assert "already has a 'admin' membership" in out

def test_wrong_database_identity(test_db, monkeypatch, capsys):
    from app.core.config import get_settings
    monkeypatch.setattr("scripts.bootstrap_initial_owner.get_settings", lambda: type('Settings', (object,), {'app_env': 'production', 'db_name': 'dukaanboost'})())
    
    code = run_script(["--firebase-uid", "user_123", "--execute", "--production-override"], monkeypatch, test_db, wrong_db=True)
    assert code == 1
    out, err = capsys.readouterr()
    assert "ERROR: Expected database 'dukaanboost' in production, got 'wrong_db'." in err

def test_target_business_not_sample_profile(test_db, monkeypatch, capsys):
    test_db.add(BusinessProfileModel(business_id="biz_test_003", merchant_name="N3", business_name="B3", industry="Retail", business_type="B2C", location="NY", email="test3@example.com", is_sample_profile=False))
    test_db.commit()
    code = run_script(["--firebase-uid", "user_123", "--business-id", "biz_test_003", "--execute"], monkeypatch, test_db)
    assert code == 1
    out, err = capsys.readouterr()
    assert "is not a legacy sample profile. Refusing to bootstrap." in err

