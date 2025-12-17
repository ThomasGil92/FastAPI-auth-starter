"""Repository layer for User database operations.

This module provides data access functions for User entities,
including user creation and retrieval with password hashing.
"""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from models.user import User
from models.role import Role
from pwdlib import PasswordHash
from fastapi import HTTPException
from sqlalchemy.orm.exc import NoResultFound


async def get_user_by_email(db: AsyncSession, email: str):
    """Retrieve a user by their email address.

    Args:
        db: Database session
        email: Email address of the user to find

    Returns:
        User object if found, None otherwise
    """
    try:    
        result = await db.execute(
            select(User).options(selectinload(User.role)).where(User.email == email)
        )
    except NoResultFound:
        return None
    return result.scalar_one_or_none()


async def create_user(
    db: AsyncSession,
    username: str,
    email: str,
    hashed_password: str,
    role_name: str,
):
    """Create a new user in the database.

    Args:
        db: Database session
        username: Unique username for the user
        email: Unique email address for the user
        hashed_password: Plain password that will be hashed
        role_name: Name of the role to assign to the user

    Returns:
        The newly created User object

    Raises:
        NoResultFound: If the specified role doesn't exist
    """
    try:
        # Fetch the role by name
        result = await db.execute(select(Role).where(Role.name == role_name))
        role = result.scalar_one()
    except NoResultFound:
        raise HTTPException(status_code=404, detail="Role not found")

    # Hash the password using Argon2 (recommended secure hashing)
    hashed_password = PasswordHash.recommended().hash(hashed_password)

    # Create the user object
    user = User(
        username=username,
        email=email,
        hashed_password=hashed_password,
        role=role,
    )
    db.add(user)
    await db.commit()
    await db.refresh(
        user, ["role"]
    )  # Refresh to get the generated ID and relationships
    return user
