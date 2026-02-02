from datetime import datetime
from enum import Enum
from typing import Optional, TYPE_CHECKING
from uuid import UUID, uuid4

from pydantic import BaseModel, EmailStr, Field, ConfigDict
from sqlalchemy import Column, String, Boolean, DateTime
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, relationship

from .base import Base, TimestampMixin, BaseEntity

if TYPE_CHECKING:
    from .household import HouseholdMemberORM


class AuthProvider(str, Enum):
    """Authentication provider types."""
    EMAIL = "email"
    GOOGLE = "google"
    APPLE = "apple"


class UserORM(Base, TimestampMixin):
    """SQLAlchemy ORM model for users."""
    __tablename__ = "users"

    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=True)
    display_name = Column(String(100), nullable=False)
    avatar_url = Column(String(500), nullable=True)
    auth_provider = Column(String(50), default=AuthProvider.EMAIL.value)
    oauth_id = Column(String(255), nullable=True, index=True)
    is_active = Column(Boolean, default=True)
    last_login_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    memberships: Mapped[list["HouseholdMemberORM"]] = relationship(
        "HouseholdMemberORM",
        back_populates="user",
        cascade="all, delete-orphan"
    )


class User(BaseEntity):
    """Pydantic model for User."""
    email: EmailStr
    display_name: str
    avatar_url: Optional[str] = None
    auth_provider: AuthProvider = AuthProvider.EMAIL
    is_active: bool = True
    last_login_at: Optional[datetime] = None


class UserCreate(BaseModel):
    """Schema for creating a new user."""
    email: EmailStr
    password: Optional[str] = None
    display_name: str
    auth_provider: AuthProvider = AuthProvider.EMAIL
    oauth_id: Optional[str] = None


class UserUpdate(BaseModel):
    """Schema for updating a user."""
    display_name: Optional[str] = None
    avatar_url: Optional[str] = None


class UserLogin(BaseModel):
    """Schema for user login."""
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    """Schema for user response (public data)."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    email: EmailStr
    display_name: str
    avatar_url: Optional[str] = None
    auth_provider: AuthProvider
    is_active: bool
    created_at: datetime
