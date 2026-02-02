from datetime import datetime, date
from enum import Enum
from typing import Optional, TYPE_CHECKING
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, ConfigDict
from sqlalchemy import Column, String, Boolean, Integer, ForeignKey, Date, DateTime, Text
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, relationship

from .base import Base, TimestampMixin, BaseEntity

if TYPE_CHECKING:
    from .household import HouseholdORM, HouseholdMemberORM


class ChoreType(str, Enum):
    """Types of chores."""
    IRREGULAR = "irregular"  # Specific timeframe, points at end
    REGULAR = "regular"  # Recurring, toggle to complete


class ChoreFrequency(str, Enum):
    """Frequency options for regular chores."""
    DAILY = "daily"
    WEEKLY = "weekly"
    BIWEEKLY = "biweekly"
    MONTHLY = "monthly"


class AssignmentStatus(str, Enum):
    """Status of a chore assignment."""
    PENDING = "pending"
    COMPLETED = "completed"
    SKIPPED = "skipped"
    OVERDUE = "overdue"


class ChoreCategory(str, Enum):
    """Categories for prebuilt chores."""
    CLEANING = "cleaning"
    KITCHEN = "kitchen"
    LAUNDRY = "laundry"
    OUTDOOR = "outdoor"
    PETS = "pets"
    GENERAL = "general"


class PrebuiltChoreORM(Base):
    """SQLAlchemy ORM model for prebuilt chore templates."""
    __tablename__ = "prebuilt_chores"

    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    name = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    icon = Column(String(50), default="default")
    suggested_points = Column(Integer, default=10)
    suggested_frequency = Column(String(20), nullable=True)
    category = Column(String(50), default=ChoreCategory.GENERAL.value)


class ChoreORM(Base, TimestampMixin):
    """SQLAlchemy ORM model for chores."""
    __tablename__ = "chores"

    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    household_id = Column(
        PGUUID(as_uuid=True),
        ForeignKey("households.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    name = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    icon = Column(String(50), default="default")
    chore_type = Column(String(20), nullable=False)
    points = Column(Integer, default=10)
    duration_days = Column(Integer, nullable=True)  # For irregular chores
    frequency = Column(String(20), nullable=True)  # For regular chores
    is_prebuilt = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)

    # Relationships
    household: Mapped["HouseholdORM"] = relationship("HouseholdORM", back_populates="chores")
    assignments: Mapped[list["ChoreAssignmentORM"]] = relationship(
        "ChoreAssignmentORM",
        back_populates="chore",
        cascade="all, delete-orphan"
    )


class ChoreAssignmentORM(Base, TimestampMixin):
    """SQLAlchemy ORM model for chore assignments."""
    __tablename__ = "chore_assignments"

    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    chore_id = Column(
        PGUUID(as_uuid=True),
        ForeignKey("chores.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    member_id = Column(
        PGUUID(as_uuid=True),
        ForeignKey("household_members.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    start_date = Column(Date, nullable=False, index=True)
    end_date = Column(Date, nullable=True)  # NULL for regular recurring
    rotation_order = Column(Integer, nullable=True)  # For alternating assignments
    is_current = Column(Boolean, default=True)
    status = Column(String(20), default=AssignmentStatus.PENDING.value, index=True)

    # Relationships
    chore: Mapped["ChoreORM"] = relationship("ChoreORM", back_populates="assignments")
    member: Mapped["HouseholdMemberORM"] = relationship("HouseholdMemberORM", back_populates="assignments")
    completions: Mapped[list["ChoreCompletionORM"]] = relationship(
        "ChoreCompletionORM",
        back_populates="assignment",
        cascade="all, delete-orphan"
    )
    skips: Mapped[list["ChoreSkipORM"]] = relationship(
        "ChoreSkipORM",
        back_populates="assignment",
        cascade="all, delete-orphan"
    )


class ChoreCompletionORM(Base):
    """SQLAlchemy ORM model for chore completions."""
    __tablename__ = "chore_completions"

    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    assignment_id = Column(
        PGUUID(as_uuid=True),
        ForeignKey("chore_assignments.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    member_id = Column(
        PGUUID(as_uuid=True),
        ForeignKey("household_members.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    completed_at = Column(DateTime(timezone=True), default=datetime.utcnow, index=True)
    points_earned = Column(Integer, nullable=False)
    notes = Column(Text, nullable=True)
    photo_url = Column(String(500), nullable=True)

    # Relationships
    assignment: Mapped["ChoreAssignmentORM"] = relationship("ChoreAssignmentORM", back_populates="completions")


class ChoreSkipORM(Base):
    """SQLAlchemy ORM model for chore skips."""
    __tablename__ = "chore_skips"

    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    assignment_id = Column(
        PGUUID(as_uuid=True),
        ForeignKey("chore_assignments.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    skipped_by_id = Column(
        PGUUID(as_uuid=True),
        ForeignKey("household_members.id", ondelete="CASCADE"),
        nullable=False
    )
    reason = Column(Text, nullable=True)
    skipped_at = Column(DateTime(timezone=True), default=datetime.utcnow)

    # Relationships
    assignment: Mapped["ChoreAssignmentORM"] = relationship("ChoreAssignmentORM", back_populates="skips")


# Pydantic Models

class PrebuiltChore(BaseModel):
    """Pydantic model for prebuilt chore template."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    description: Optional[str] = None
    icon: str = "default"
    suggested_points: int = 10
    suggested_frequency: Optional[ChoreFrequency] = None
    category: ChoreCategory = ChoreCategory.GENERAL


class Chore(BaseEntity):
    """Pydantic model for Chore."""
    household_id: UUID
    name: str
    description: Optional[str] = None
    icon: str = "default"
    chore_type: ChoreType
    points: int = 10
    duration_days: Optional[int] = None
    frequency: Optional[ChoreFrequency] = None
    is_prebuilt: bool = False
    is_active: bool = True


class ChoreCreate(BaseModel):
    """Schema for creating a chore."""
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None
    icon: str = "default"
    chore_type: ChoreType
    points: int = Field(default=10, ge=1, le=100)
    duration_days: Optional[int] = Field(None, ge=1, le=365)
    frequency: Optional[ChoreFrequency] = None


class ChoreUpdate(BaseModel):
    """Schema for updating a chore."""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = None
    icon: Optional[str] = None
    points: Optional[int] = Field(None, ge=1, le=100)
    duration_days: Optional[int] = Field(None, ge=1, le=365)
    frequency: Optional[ChoreFrequency] = None
    is_active: Optional[bool] = None


class ChoreResponse(BaseModel):
    """Schema for chore response."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    household_id: UUID
    name: str
    description: Optional[str] = None
    icon: str
    chore_type: ChoreType
    points: int
    duration_days: Optional[int] = None
    frequency: Optional[ChoreFrequency] = None
    is_prebuilt: bool
    is_active: bool
    created_at: datetime
    updated_at: datetime


class ChoreAssignment(BaseEntity):
    """Pydantic model for chore assignment."""
    chore_id: UUID
    member_id: UUID
    start_date: date
    end_date: Optional[date] = None
    rotation_order: Optional[int] = None
    is_current: bool = True
    status: AssignmentStatus = AssignmentStatus.PENDING


class ChoreAssignmentCreate(BaseModel):
    """Schema for creating a chore assignment."""
    member_ids: list[UUID] = Field(..., min_length=1)
    start_date: date
    end_date: Optional[date] = None
    rotation: bool = False  # If true, members rotate


class ChoreAssignmentResponse(BaseModel):
    """Schema for chore assignment response."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    chore_id: UUID
    member_id: UUID
    start_date: date
    end_date: Optional[date] = None
    rotation_order: Optional[int] = None
    is_current: bool
    status: AssignmentStatus
    created_at: datetime
    # Joined fields
    chore_name: Optional[str] = None
    chore_icon: Optional[str] = None
    chore_points: Optional[int] = None
    member_name: Optional[str] = None
    member_avatar: Optional[str] = None


class ChoreCompletion(BaseModel):
    """Pydantic model for chore completion."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    assignment_id: UUID
    member_id: UUID
    completed_at: datetime
    points_earned: int
    notes: Optional[str] = None
    photo_url: Optional[str] = None


class ChoreCompleteRequest(BaseModel):
    """Schema for completing a chore."""
    notes: Optional[str] = None


class ChoreSkip(BaseModel):
    """Pydantic model for chore skip."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    assignment_id: UUID
    skipped_by_id: UUID
    reason: Optional[str] = None
    skipped_at: datetime


class ChoreSkipRequest(BaseModel):
    """Schema for skipping a chore."""
    password: str
    reason: Optional[str] = None
