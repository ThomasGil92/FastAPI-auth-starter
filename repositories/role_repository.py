"""Repository layer for Role database operations.

This module provides data access functions for Role entities,
abstracting database queries from business logic.
"""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from models.role import Role


async def get_role_by_name(db: AsyncSession, name: str):
    """Retrieve a role by its name.
    
    Args:
        db: Database session
        name: Name of the role to find
        
    Returns:
        Role object if found, None otherwise
    """
    result = await db.execute(select(Role).where(Role.name == name))
    return result.scalar_one_or_none()


async def create_role(db: AsyncSession, name: str):
    """Create a new role in the database.
    
    Args:
        db: Database session
        name: Name of the role to create
        
    Returns:
        The newly created Role object
    """
    role = Role(name=name)
    db.add(role)
    await db.commit()
    await db.refresh(role)  # Refresh to get the generated ID
    return role
