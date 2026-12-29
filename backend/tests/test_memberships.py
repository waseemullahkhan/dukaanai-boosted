import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch
from app.main import app
from app.models.db_models import UserBusinessMembershipModel, BusinessProfileModel
from app.core.database import get_db

@pytest.fixture
def client(db_session):
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()

def mock_auth(uid, email="test@example.com"):
    def _mock_verify(*args, **kwargs):
        return {"uid": uid, "email": email, "email_verified": True}
    return patch("app.core.auth.auth.verify_id_token", side_effect=_mock_verify)

def create_membership(db, uid, biz_id, role="admin", status="active", biz_name="Test Biz"):
    # Ensure profile exists
    if not db.query(BusinessProfileModel).filter_by(business_id=biz_id).first():
        profile = BusinessProfileModel(business_id=biz_id, merchant_name="Test", business_name=biz_name, industry="Tech", business_type="SaaS", location="US", email="test@biz.com")
        db.add(profile)
    
    membership = UserBusinessMembershipModel(firebase_uid=uid, business_id=biz_id, role=role, status=status)
    db.add(membership)
    db.commit()
    db.refresh(membership)
    return membership

def test_memberships_missing_auth(client):
    response = client.get("/api/auth/memberships")
    assert response.status_code == 401
    assert "Missing Authorization" in response.json()["error"]["message"]

def test_memberships_no_memberships(client, db_session):
    with mock_auth("user_no_members"):
        response = client.get("/api/auth/memberships", headers={"Authorization": "Bearer fake"})
        assert response.status_code == 200
        assert len(response.json()["data"]) == 0

def test_memberships_one_membership(client, db_session):
    create_membership(db_session, "user_one_member", "biz_1", role="owner")
    
    with mock_auth("user_one_member"):
        response = client.get("/api/auth/memberships", headers={"Authorization": "Bearer fake"})
        assert response.status_code == 200
        data = response.json()["data"]
        assert len(data) == 1
        assert data[0]["business_id"] == "biz_1"
        assert data[0]["role"] == "owner"
        assert data[0]["business"]["business_name"] == "Test Biz"

def test_memberships_multiple_memberships(client, db_session):
    create_membership(db_session, "user_multi", "biz_2", role="admin", biz_name="Biz 2")
    create_membership(db_session, "user_multi", "biz_3", role="member", biz_name="Biz 3")
    
    with mock_auth("user_multi"):
        response = client.get("/api/auth/memberships", headers={"Authorization": "Bearer fake"})
        assert response.status_code == 200
        data = response.json()["data"]
        assert len(data) == 2
        roles = {d["business_id"]: d["role"] for d in data}
        assert roles["biz_2"] == "admin"
        assert roles["biz_3"] == "member"

def test_memberships_inactive(client, db_session):
    create_membership(db_session, "user_inactive", "biz_4", status="suspended")
    
    with mock_auth("user_inactive"):
        response = client.get("/api/auth/memberships", headers={"Authorization": "Bearer fake"})
        assert response.status_code == 200
        assert len(response.json()["data"]) == 0

def test_cross_user_isolation(client, db_session):
    create_membership(db_session, "user_A", "biz_A")
    create_membership(db_session, "user_B", "biz_B")
    
    with mock_auth("user_A"):
        response = client.get("/api/auth/memberships", headers={"Authorization": "Bearer fake"})
        assert response.status_code == 200
        data = response.json()["data"]
        assert len(data) == 1
        assert data[0]["business_id"] == "biz_A"

def test_unauthorized_x_business_id(client, db_session):
    create_membership(db_session, "user_C", "biz_C")
    
    with mock_auth("user_C"):
        response = client.get("/api/business/profile", headers={"Authorization": "Bearer fake", "X-Business-ID": "biz_A"})
        assert response.status_code == 403
        assert "Unauthorized for this business" in response.json()["error"]["message"]

def test_authorized_x_business_id(client, db_session):
    create_membership(db_session, "user_D", "biz_D", role="owner")
    
    with mock_auth("user_D"):
        response = client.get("/api/business/profile", headers={"Authorization": "Bearer fake", "X-Business-ID": "biz_D"})
        assert response.status_code == 200
        assert response.json()["data"]["business_name"] == "Test Biz"

def test_multiple_memberships_requires_x_business_id(client, db_session):
    create_membership(db_session, "user_E", "biz_E1")
    create_membership(db_session, "user_E", "biz_E2")
    
    with mock_auth("user_E"):
        response = client.get("/api/business/profile", headers={"Authorization": "Bearer fake"})
        assert response.status_code == 409
        assert "Multiple memberships found" in response.json()["error"]["message"]