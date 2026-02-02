from datetime import datetime
from enum import Enum
from typing import Optional, TYPE_CHECKING
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, ConfigDict
from sqlalchemy import Column, String, Boolean, Integer, ForeignKey, DateTime
from sqlalchemy.dialects.postgresql import UUID as PGUUID, JSONB
from sqlalchemy.orm import Mapped, relationship

from .base import Base, TimestampMixin, BaseEntity

if TYPE_CHECKING:
    from .user import UserORM
    from .chore import ChoreORM, ChoreAssignmentORM


class MemberRole(str, Enum):
    """Household member roles."""
    ADMIN = "admin"
    MEMBER = "member"


class HouseholdORM(Base, TimestampMixin):
    """SQLAlchemy ORM model for households."""
    __tablename__ = "households"

    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    name = Column(String(100), nullable=False)
    invite_code = Column(String(8), unique=True, nullable=False, index=True)
    skip_password_hash = Column(String(255), nullable=False)
    settings = Column(JSONB, default=dict)

    # Relationships
    members: Mapped[list["HouseholdMemberORM"]] = relationship(
        "HouseholdMemberORM",
        back_populates="household",
        cascade="all, delete-orphan"
    )
    chores: Mapped[list["ChoreORM"]] = relationship(
        "ChoreORM",
        back_populates="household",
        cascade="all, delete-orphan"
    )


class HouseholdMemberORM(Base, TimestampMixin):
    """SQLAlchemy ORM model for household members."""
    __tablename__ = "household_members"

    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    household_id = Column(
        PGUUID(as_uuid=True),
        ForeignKey("households.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    user_id = Column(
        PGUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    role = Column(String(20), default=MemberRole.MEMBER.value)
    total_points = Column(Integer, default=0)
    weekly_points = Column(Integer, default=0)
    monthly_points = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
    joined_at = Column(DateTime(timezone=True), default=datetime.utcnow)

    # Relationships
    household: Mapped["HouseholdORM"] = relationship("HouseholdORM", back_populates="members")
    user: Mapped["UserORM"] = relationship("UserORM", back_populates="memberships")
    assignments: Mapped[list["ChoreAssignmentORM"]] = relationship(
        "ChoreAssignmentORM",
        back_populates="member",
        cascade="all, delete-orphan"
    )


class Household(BaseEntity):
    """Pydantic model for Household."""
    name: str
    invite_code: str
    settings: dict = Field(default_factory=dict)


class HouseholdMember(BaseEntity):
    """Pydantic model for Household Member."""
    household_id: UUID
    user_id: UUID
    role: MemberRole = MemberRole.MEMBER
    total_points: int = 0
    weekly_points: int = 0
    monthly_points: int = 0
    is_active: bool = True
    joined_at: datetime = Field(default_factory=datetime.utcnow)


class HouseholdCreate(BaseModel):
    """Schema for creating a household."""
    name: str = Field(..., min_length=1, max_length=100)
    skip_password: str = Field(..., min_length=4, max_length=50)


class HouseholdUpdate(BaseModel):
    """Schema for updating a household."""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    settings: Optional[dict] = None


class HouseholdJoin(BaseModel):
    """Schema for joining a household."""
    invite_code: str = Field(..., min_length=8, max_length=8)


class HouseholdResponse(BaseModel):
    """Schema for household response."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    invite_code: str
    settings: dict
    created_at: datetime


class HouseholdMemberResponse(BaseModel):
    """Schema for household member response."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    household_id: UUID
    user_id: UUID
    role: MemberRole
    total_points: int
    weekly_points: int
    monthly_points: int
    is_active: bool
    joined_at: datetime
    display_name: Optional[str] = None
    avatar_url: Optional[str] = None


class SkipPasswordUpdate(BaseModel):
    """Schema for updating skip password."""
    current_password: str
    new_password: str = Field(..., min_length=4, max_length=50)
