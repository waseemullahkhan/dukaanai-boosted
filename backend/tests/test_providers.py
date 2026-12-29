import os
import pytest
from app.services.ai_provider import get_ai_provider, VertexAIProvider, MockAIProvider

def test_mock_provider_default():
    # Ensure it defaults to Mock when AI_PROVIDER is not set or set to mock
    os.environ["AI_PROVIDER"] = "mock"
    provider = get_ai_provider()
    assert isinstance(provider, MockAIProvider)
    assert provider.is_mock is True

def test_vertex_provider_missing_credentials():
    os.environ["AI_PROVIDER"] = "vertex"
    if "GOOGLE_CLOUD_PROJECT" in os.environ:
        del os.environ["GOOGLE_CLOUD_PROJECT"]
        
    with pytest.raises(ValueError, match="missing GOOGLE_CLOUD_PROJECT or GOOGLE_CLOUD_LOCATION"):
        get_ai_provider()

def test_vertex_provider_with_credentials():
    os.environ["AI_PROVIDER"] = "vertex"
    os.environ["GOOGLE_CLOUD_PROJECT"] = "test-project"
    os.environ["GOOGLE_CLOUD_LOCATION"] = "us-central1"
    
    try:
        provider = get_ai_provider()
        assert isinstance(provider, VertexAIProvider)
        assert provider.is_mock is False
    finally:
        os.environ["AI_PROVIDER"] = "mock"
        del os.environ["GOOGLE_CLOUD_PROJECT"]
        del os.environ["GOOGLE_CLOUD_LOCATION"]
