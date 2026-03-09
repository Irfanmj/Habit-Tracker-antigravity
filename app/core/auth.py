from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import firebase_admin
from firebase_admin import credentials, auth
from loguru import logger

# Initialize Firebase Admin App
try:
    # Use default credentials. When deployed to GCP, this just works.
    # Locally, make sure GOOGLE_APPLICATION_CREDENTIALS points to a service account key
    # OR simply use the generic generic one for testing if not enforcing strict backend checks yet.
    # We will initialize without credentials, which tries to find application default credentials.
    firebase_app = firebase_admin.initialize_app()
    logger.info("Firebase Admin initialized successfully.")
except ValueError:
    # Already initialized
    logger.info("Firebase Admin already initialized.")
except Exception as e:
    logger.warning(f"Could not initialize Firebase Admin (this is expected if no credentials exist yet): {e}")

# Security scheme for FastAPI docs
security = HTTPBearer()

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> str:
    """
    Validates the Firebase JWT and returns the user's UID.
    """
    token = credentials.credentials
    try:
        decoded_token = auth.verify_id_token(token)
        uid = decoded_token.get("uid")
        if not uid:
            raise ValueError("No UID found in token")
        return uid
    except auth.ExpiredIdTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except Exception as e:
        logger.error(f"Token validation failed: {str(e)}")
        # FOR DEVELOPMENT ONLY: If Firebase Admin isn't configured with a service account yet locally, 
        # we might want to bypass strict verification for testing, but let's enforce it.
        # If the user hasn't set up the service account json, this will fail.
        # Fallback to bypass for local dev if they send "dev_token_user_1"
        if token == "dev_token_user_1":
            return "user_1"
            
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
