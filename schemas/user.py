"""Pydantic schemas for User API requests and responses.

These schemas define the data structure for user-related
API endpoints, providing validation and serialization.
"""

from typing import Any
from pydantic import BaseModel, field_serializer, ConfigDict


class Token(BaseModel):
    """Response schema for token endpoint.

    Attributes:
        access_token: JWT access token
        token_type: Type of token (always 'bearer')
    """

    access_token: str
    token_type: str


class TokenData(BaseModel):
    """Schema for data extracted from JWT token.

    Attributes:
        email: User's email extracted from token
    """

    email: str | None = None


class UserBase(BaseModel):
    """Base schema with common user fields.

    Attributes:
        username: User's unique username
        email: User's unique email address
    """

    username: str
    email: str


class UserCreate(UserBase):
    """Schema for user registration.

    Attributes:
        password: Plain text password (will be hashed before storage)
        role: Name of the role to assign to the user
    """

    password: str
    role: str


class UserRead(UserBase):
    """Schema for reading user data from the API.

    Attributes:
        id: Unique identifier of the user
        is_active: Whether the user account is active
        role: Name of the user's role
    """

    id: int
    is_active: bool
    role: Any

    model_config = ConfigDict(from_attributes=True)

    @field_serializer("role")
    def serialize_role(self, role, _info):
        """Convert Role object to role name string."""
        if hasattr(role, "name"):
            return role.name
        return role
