import pytest
from tests.test_api import client

def test_auth_rate_limit(client):
    responses = []
    
    for _ in range(7):
        response = client.get("/api/auth/memberships", headers={"Authorization": "Bearer bad-token"})
        responses.append(response.status_code)
    
    assert 429 in responses

