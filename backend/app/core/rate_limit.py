from slowapi import Limiter
from slowapi.util import get_remote_address
from fastapi import Request
import os

def get_user_id(request: Request) -> str:
    """
    Extract user ID from request state if authenticated.
    Fallback to IP address.
    """
    if hasattr(request.state, "user") and request.state.user:
        return request.state.user.uid
    return get_remote_address(request)

# In-memory limiter. Document: This is per-instance, not globally consistent across Cloud Run instances.
limiter = Limiter(key_func=get_user_id, default_limits=["100/minute"])

