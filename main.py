"""Main FastAPI application with JWT authentication and role-based access control.

This module sets up the FastAPI application with endpoints for:
- User registration and authentication
- Role management
- Protected routes with role-based access
"""

from datetime import timedelta
from typing import Annotated
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from database import get_db
from sqlalchemy.ext.asyncio import AsyncSession
from repositories.user_repository import get_user_by_email
from models.user import Base
from database import engine
from dependencies.auth import require_role, get_current_active_user
from schemas.role import RoleCreate, RoleRead
from schemas.user import UserCreate, UserRead
from repositories.role_repository import get_role_by_name, create_role as create_role_db
from repositories.user_repository import create_user as create_user_db
from dependencies.auth import create_access_token, authenticate_user
from models.user import User
from schemas.user import Token

# Token expiration time in minutes
ACCESS_TOKEN_EXPIRE_MINUTES = 30


# Initialize FastAPI application
app = FastAPI()


@app.on_event("startup")
async def on_startup():
    """Initialize database tables on application startup.

    Creates all tables defined in SQLAlchemy models if they don't exist.
    """
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


@app.post("/token")
async def login_for_access_token(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: AsyncSession = Depends(get_db),
) -> Token:
    """OAuth2 compatible token login endpoint.

    Authenticates user credentials and returns a JWT access token.

    Args:
        form_data: OAuth2 form with email (username field) and password
        db: Database session

    Returns:
        Token object with access_token and token_type

    Raises:
        HTTPException: If credentials are invalid (401 Unauthorized)
    """
    # Authenticate user with email and password
    user = await authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    # Create JWT token with expiration
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    return Token(access_token=access_token, token_type="bearer")


@app.post("/roles", response_model=RoleRead, status_code=status.HTTP_201_CREATED)
async def create_role(
    role_in: RoleCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role("admin")),
):
    """Create a new role (admin only).

    Args:
        role_in: Role data with name
        db: Database session
        user: Current authenticated user (must have 'admin' role)

    Returns:
        The created role

    Raises:
        HTTPException: If role already exists (400) or user lacks permissions (403)
    """
    # Check if role already exists
    existing_role = await get_role_by_name(db, role_in.name)
    if existing_role:
        raise HTTPException(status_code=400, detail="Role already exists")
    # Create the role
    role = await create_role_db(db, role_in.name)
    return role


@app.get("/users/me/", response_model=UserRead)
async def read_users_me(
    current_user: Annotated[User, Depends(get_current_active_user)],
):
    """Get current authenticated user's information.

    Args:
        current_user: The authenticated user from JWT token

    Returns:
        Current user's data
    """
    return current_user


@app.get("/admin")
async def admin_route(user=Depends(require_role("admin"))):
    """Example protected route for admins only.

    Args:
        user: Current authenticated user (must have 'admin' role)

    Returns:
        Welcome message for admin

    Raises:
        HTTPException: If user doesn't have admin role (403 Forbidden)
    """
    return {"message": "Welcome admin"}


@app.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def create_user(new_user: UserCreate, db: AsyncSession = Depends(get_db)):
    """Register a new user.

    Args:
        new_user: User registration data (username, email, password, role)
        db: Database session

    Returns:
        The created user

    Raises:
        HTTPException: If user already exists (400) or role doesn't exist
    """
    # Check if user already exists
    existing_user = await get_user_by_email(db, new_user.email)
    if existing_user:
        raise HTTPException(status_code=400, detail="User already exists")
    print(new_user)  # Debug log
    # Create user with hashed password
    user = await create_user_db(
        email=new_user.email,
        db=db,
        username=new_user.username,
        hashed_password=new_user.password,
        role_name=new_user.role,
    )
    return user
