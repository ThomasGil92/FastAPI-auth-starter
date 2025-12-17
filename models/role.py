"""Role model for user role-based access control.

This module defines the Role entity used for managing user permissions
and access levels in the application.
"""

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.ext.declarative import declarative_base

# Base class for all SQLAlchemy models
Base = declarative_base()


class Role(Base):
    """Role model representing user roles in the system.
    
    Attributes:
        id: Primary key identifier
        name: Unique role name (e.g., 'admin', 'user')
        users: Relationship to users with this role
    """
    __tablename__ = "roles"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String, unique=True)

    # One-to-many relationship: one role can have many users
    users = relationship("User", back_populates="role")
