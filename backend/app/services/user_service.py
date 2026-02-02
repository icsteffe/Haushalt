from typing import Optional, Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from ..models.user import UserORM, UserUpdate
from ..models.household import HouseholdMemberORM
from ..core.exceptions import NotFoundException
from .base import BaseService


class UserService(BaseService[UserORM]):
    """Service for user operations."""

    def __init__(self, db: AsyncSession):
        super().__init__(db)

    async def get_by_id(self, id: UUID) -> Optional[UserORM]:
        """Get user by ID."""
        result = await self.db.execute(
            select(UserORM).where(UserORM.id == id)
        )
        return result.scalar_one_or_none()

    async def get_by_email(self, email: str) -> Optional[UserORM]:
        """Get user by email."""
        result = await self.db.execute(
            select(UserORM).where(UserORM.email == email)
        )
        return result.scalar_one_or_none()

    async def create(self, data: dict[str, Any]) -> UserORM:
        """Create a new user."""
        user = UserORM(**data)
        self.db.add(user)
        await self.db.commit()
        await self.db.refresh(user)
        return user

    async def update(self, id: UUID, data: dict[str, Any]) -> Optional[UserORM]:
        """Update a user."""
        user = await self.get_by_id(id)
        if not user:
            raise NotFoundException("User not found")

        for key, value in data.items():
            if value is not None and hasattr(user, key):
                setattr(user, key, value)

        await self.db.commit()
        await self.db.refresh(user)
        return user

    async def delete(self, id: UUID) -> bool:
        """Delete (deactivate) a user."""
        user = await self.get_by_id(id)
        if not user:
            return False

        user.is_active = False
        await self.db.commit()
        return True

    async def update_profile(self, user_id: UUID, update_data: UserUpdate) -> UserORM:
        """Update user profile."""
        user = await self.get_by_id(user_id)
        if not user:
            raise NotFoundException("User not found")

        update_dict = update_data.model_dump(exclude_unset=True)
        return await self.update(user_id, update_dict)

    async def get_user_households(self, user_id: UUID) -> list[HouseholdMemberORM]:
        """Get all households a user is a member of."""
        result = await self.db.execute(
            select(HouseholdMemberORM)
            .options(selectinload(HouseholdMemberORM.household))
            .where(
                HouseholdMemberORM.user_id == user_id,
                HouseholdMemberORM.is_active == True
            )
        )
        return list(result.scalars().all())
