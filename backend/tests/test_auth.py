import pytest
from unittest.mock import patch
from fastapi import HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials

from app.core.auth import get_current_user, FirebaseUser
from firebase_admin import auth

def test_get_current_user_valid_token():
    mock_decoded_token = {
        "uid": "test-uid-123",
        "email": "test@example.com",
        "email_verified": True
    }
    with patch("app.core.auth.auth.verify_id_token", return_value=mock_decoded_token):
        creds = HTTPAuthorizationCredentials(scheme="Bearer", credentials="valid-token")
        mock_request = Request({"type": "http"})
        user = get_current_user(mock_request, creds)
        assert isinstance(user, FirebaseUser)
        assert user.uid == "test-uid-123"
        assert user.email == "test@example.com"
        assert user.email_verified is True

def test_get_current_user_missing_credentials():
    with pytest.raises(HTTPException) as exc_info:
        mock_request = Request({"type": "http"})
        get_current_user(mock_request, None)
    assert exc_info.value.status_code == 401
    assert "Missing Authorization" in exc_info.value.detail

def test_get_current_user_expired_token():
    with patch("app.core.auth.auth.verify_id_token", side_effect=auth.ExpiredIdTokenError("expired", cause="test")):
        creds = HTTPAuthorizationCredentials(scheme="Bearer", credentials="expired-token")
        with pytest.raises(HTTPException) as exc_info:
            mock_request = Request({"type": "http"})
            get_current_user(mock_request, creds)
        assert exc_info.value.status_code == 401
        assert "expired" in exc_info.value.detail.lower()

def test_get_current_user_revoked_token():
    with patch("app.core.auth.auth.verify_id_token", side_effect=auth.RevokedIdTokenError("revoked")):
        creds = HTTPAuthorizationCredentials(scheme="Bearer", credentials="revoked-token")
        with pytest.raises(HTTPException) as exc_info:
            mock_request = Request({"type": "http"})
            get_current_user(mock_request, creds)
        assert exc_info.value.status_code == 401
        assert "revoked" in exc_info.value.detail.lower()

def test_get_current_user_invalid_token():
    with patch("app.core.auth.auth.verify_id_token", side_effect=auth.InvalidIdTokenError("invalid")):
        creds = HTTPAuthorizationCredentials(scheme="Bearer", credentials="invalid-token")
        with pytest.raises(HTTPException) as exc_info:
            mock_request = Request({"type": "http"})
            get_current_user(mock_request, creds)
        assert exc_info.value.status_code == 401
        assert "invalid" in exc_info.value.detail.lower()

def test_get_current_user_missing_uid():
    mock_decoded_token = {"email": "test@example.com"}  # no uid
    with patch("app.core.auth.auth.verify_id_token", return_value=mock_decoded_token):
        creds = HTTPAuthorizationCredentials(scheme="Bearer", credentials="token-without-uid")
        with pytest.raises(HTTPException) as exc_info:
            mock_request = Request({"type": "http"})
            get_current_user(mock_request, creds)
        assert exc_info.value.status_code == 401
        assert "missing UID" in exc_info.value.detail or "Could not validate" in exc_info.value.detail

def test_get_current_user_firebase_not_initialized():
    with patch("app.core.auth.auth.verify_id_token", side_effect=ValueError("The default Firebase app does not exist.")):
        creds = HTTPAuthorizationCredentials(scheme="Bearer", credentials="any-token")
        with pytest.raises(HTTPException) as exc_info:
            mock_request = Request({"type": "http"})
            get_current_user(mock_request, creds)
        assert exc_info.value.status_code == 401
        assert "Firebase initialization" in exc_info.value.detail
