"""Authentication and authorization dependencies.

This module provides JWT-based authentication, password verification,
and role-based access control for FastAPI endpoints.
"""

from typing import Annotated
import jwt
from jwt.exceptions import InvalidTokenError
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession
from config import settings
from models.user import User
from database import get_db
from repositories.user_repository import get_user_by_email
from datetime import datetime, timedelta, timezone
from pwdlib import PasswordHash

# OAuth2 scheme for token authentication
# tokenUrl points to the endpoint that generates tokens
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")
password_hash = PasswordHash.recommended()

def verify_password(plain_password, hashed_password):
    """Verify a plain password against a hashed password.
    
    Args:
        plain_password: The plain text password to verify
        hashed_password: The hashed password to compare against
        
    Returns:
        True if password matches, False otherwise
    """
    return password_hash.verify(plain_password, hashed_password)





async def authenticate_user(db: AsyncSession, email: str, password: str):
    """Authenticate a user by email and password.
    
    Args:
        db: Database session
        email: User's email address
        password: Plain text password to verify
        
    Returns:
        User object if authentication succeeds, None otherwise
    """
    user = await get_user_by_email(db, email)
    if not user:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user


def create_access_token(data: dict, expires_delta: timedelta | None = None):
    """Create a JWT access token.
    
    Args:
        data: Dictionary containing claims to encode in the token (e.g., {'sub': email})
        expires_delta: Optional expiration time delta. Defaults to 15 minutes if not provided
        
    Returns:
        Encoded JWT token as a string
    """
    to_encode = data.copy()
    # Set expiration time
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    # Encode the JWT with the secret key and algorithm from settings
    encoded_jwt = jwt.encode(
        to_encode, settings.secret_key, algorithm=settings.algorithm
    )
    return encoded_jwt


async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)], db: AsyncSession = Depends(get_db)
):
    """Dependency to get the current authenticated user from JWT token.
    
    Args:
        token: JWT token extracted from Authorization header
        db: Database session
        
    Returns:
        User object of the authenticated user
        
    Raises:
        HTTPException: If token is invalid or user not found (401 Unauthorized)
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        # Decode and verify the JWT token
        payload = jwt.decode(
            token, settings.secret_key, algorithms=[settings.algorithm]
        )
        # Extract email from the 'sub' (subject) claim
        email: str | None = payload.get("sub")
        if email is None:
            raise credentials_exception
    except InvalidTokenError:
        raise credentials_exception
    # Fetch user from database
    user = await get_user_by_email(db, email=email)
    if user is None:
        raise credentials_exception
    return user


async def get_current_active_user(
    current_user: Annotated[User, Depends(get_current_user)],
):
    """Dependency to get the current active user.
    
    Ensures the authenticated user's account is active.
    
    Args:
        current_user: The authenticated user from get_current_user
        
    Returns:
        User object if account is active
        
    Raises:
        HTTPException: If user account is disabled (400 Bad Request)
    """
    if not current_user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user


def require_role(required_role: str):
    """Dependency factory for role-based access control.
    
    Creates a dependency that checks if the current user has the required role.
    
    Args:
        required_role: The role name required to access the endpoint (e.g., 'admin')
        
    Returns:
        A dependency function that validates the user's role
        
    Example:
        @app.get("/admin")
        async def admin_route(user=Depends(require_role("admin"))):
            return {"message": "Welcome admin"}
    """
    async def checker(current_user: User = Depends(get_current_active_user)):
        """Check if the current user has the required role.
        
        Raises:
            HTTPException: If user doesn't have the required role (403 Forbidden)
        """
        if current_user.role.name != required_role:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions",
            )
        return current_user

    return checker
