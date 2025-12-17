"""Pydantic schemas for Role API requests and responses.

These schemas define the data structure for role-related
API endpoints, providing validation and serialization.
"""

from pydantic import BaseModel


class RoleCreate(BaseModel):
    """Schema for creating a new role.
    
    Attributes:
        name: The name of the role to create
    """
    name: str


class RoleRead(BaseModel):
    """Schema for reading role data from the API.
    
    Attributes:
        id: Unique identifier of the role
        name: Name of the role
    """
    id: int
    name: str

    class Config:
        # Allow creation from ORM models (SQLAlchemy objects)
        from_attributes = True
