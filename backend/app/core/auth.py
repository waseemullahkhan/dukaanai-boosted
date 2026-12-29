import logging
from typing import Optional, List

from fastapi import Depends, HTTPException, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import firebase_admin
from firebase_admin import auth, credentials
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db
from app.models.db_models import UserBusinessMembershipModel, BusinessProfileModel

logger = logging.getLogger(__name__)

# Initialize Firebase Admin SDK using Application Default Credentials (ADC)
try:
    firebase_admin.get_app()
except ValueError:
    try:
        firebase_admin.initialize_app()
        logger.info("Firebase Admin SDK initialized successfully using ADC.")
    except Exception as e:
        logger.warning(f"Firebase Admin SDK initialization failed: {e}. Check ADC or GOOGLE_APPLICATION_CREDENTIALS.")

security = HTTPBearer(auto_error=False)

class FirebaseUser(BaseModel):
    uid: str
    email: Optional[str] = None
    email_verified: bool = False

def get_current_user(request: Request, credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)) -> FirebaseUser:
    """
    FastAPI dependency that extracts and validates the Firebase ID token from the Authorization header.
    Validates signature, expiry, audience, issuer, and checks for revocation.
    """
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing Authorization bearer token"
        )
    
    token = credentials.credentials
    try:
        decoded_token = auth.verify_id_token(token, check_revoked=True)
        
        uid = decoded_token.get("uid")
        if not uid:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token missing UID claim"
            )
            
        user_obj = FirebaseUser(
            uid=uid,
            email=decoded_token.get("email"),
            email_verified=decoded_token.get("email_verified", False)
        )
        request.state.user = user_obj
        return user_obj
    except auth.RevokedIdTokenError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token has been revoked")
    except auth.ExpiredIdTokenError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token has expired")
    except auth.InvalidIdTokenError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid authentication token")
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Firebase initialization missing or bad token format")
    except Exception as e:
        logger.error(f"Unexpected Firebase auth error: {e}")
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Could not validate credentials")


def get_current_membership(
    request: Request,
    user: FirebaseUser = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> UserBusinessMembershipModel:
    """
    Resolves the user's active business membership.
    If X-Business-ID is supplied, it verifies membership for that business.
    If omitted and the user has exactly one membership, it auto-selects it.
    Otherwise it raises an error.
    """
    x_business_id = request.headers.get("x-business-id")
    
    memberships = db.scalars(
        select(UserBusinessMembershipModel)
        .where(
            UserBusinessMembershipModel.firebase_uid == user.uid,
            UserBusinessMembershipModel.status == "active"
        )
    ).all()
    
    if not memberships:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User has no active business memberships")
        
    if x_business_id:
        membership = next((m for m in memberships if m.business_id == x_business_id), None)
        if not membership:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Unauthorized for this business")
        return membership
    else:
        if len(memberships) == 1:
            return memberships[0]
        else:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Multiple memberships found. Please select a business using X-Business-ID header."
            )

def get_current_business(membership: UserBusinessMembershipModel = Depends(get_current_membership)) -> str:
    """Returns the authorized business_id."""
    return membership.business_id

def require_business_role(allowed_roles: List[str]):
    """
    Dependency factory to enforce business role permissions.
    """
    def role_checker(membership: UserBusinessMembershipModel = Depends(get_current_membership)):
        if membership.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Insufficient permissions. Required one of: {', '.join(allowed_roles)}"
            )
        return membership
    return role_checker
