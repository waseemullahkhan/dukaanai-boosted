import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_auth_rate_limit():
    responses = []
    # Test hitting an endpoint where mock user is configured.
    # The `test_api.py` sets up dependency overrides for get_current_user. Let's do that here too.
    from app.core.auth import get_current_user, FirebaseUser
    
    app.dependency_overrides[get_current_user] = lambda: FirebaseUser(uid="test-user")
    
    for _ in range(7):
        response = client.get("/api/auth/memberships")
        responses.append(response.status_code)
    
    app.dependency_overrides.clear()
    print(responses)
    assert 429 in responses
