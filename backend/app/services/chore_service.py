from typing import Optional, Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from ..models.chore import (
    ChoreORM, PrebuiltChoreORM, ChoreCreate, ChoreUpdate, ChoreType
)
from ..core.exceptions import NotFoundException, ForbiddenException
from .base import BaseService


class ChoreService(BaseService[ChoreORM]):
    """Service for chore operations."""

    def __init__(self, db: AsyncSession):
        super().__init__(db)

    async def get_by_id(self, id: UUID) -> Optional[ChoreORM]:
        """Get chore by ID."""
        result = await self.db.execute(
            select(ChoreORM)
            .options(selectinload(ChoreORM.assignments))
            .where(ChoreORM.id == id)
        )
        return result.scalar_one_or_none()

    async def create(self, data: dict[str, Any]) -> ChoreORM:
        """Create a new chore."""
        chore = ChoreORM(**data)
        self.db.add(chore)
        await self.db.commit()
        await self.db.refresh(chore)
        return chore

    async def update(self, id: UUID, data: dict[str, Any]) -> Optional[ChoreORM]:
        """Update a chore."""
        chore = await self.get_by_id(id)
        if not chore:
            raise NotFoundException("Chore not found")

        for key, value in data.items():
            if value is not None and hasattr(chore, key):
                setattr(chore, key, value)

        await self.db.commit()
        await self.db.refresh(chore)
        return chore

    async def delete(self, id: UUID) -> bool:
        """Soft delete a chore (set inactive)."""
        chore = await self.get_by_id(id)
        if not chore:
            return False

        chore.is_active = False
        await self.db.commit()
        return True

    async def get_prebuilt_chores(self) -> list[PrebuiltChoreORM]:
        """Get all prebuilt chore templates."""
        result = await self.db.execute(
            select(PrebuiltChoreORM).order_by(PrebuiltChoreORM.category, PrebuiltChoreORM.name)
        )
        return list(result.scalars().all())

    async def get_household_chores(
        self,
        household_id: UUID,
        active_only: bool = True,
        chore_type: Optional[ChoreType] = None
    ) -> list[ChoreORM]:
        """Get all chores for a household."""
        query = select(ChoreORM).where(ChoreORM.household_id == household_id)

        if active_only:
            query = query.where(ChoreORM.is_active == True)

        if chore_type:
            query = query.where(ChoreORM.chore_type == chore_type.value)

        query = query.order_by(ChoreORM.name)

        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def create_chore(
        self,
        household_id: UUID,
        chore_data: ChoreCreate
    ) -> ChoreORM:
        """Create a new chore for a household."""
        # Validate chore type specific fields
        if chore_data.chore_type == ChoreType.IRREGULAR and not chore_data.duration_days:
            chore_data.duration_days = 7  # Default duration

        if chore_data.chore_type == ChoreType.REGULAR and not chore_data.frequency:
            from ..models.chore import ChoreFrequency
            chore_data.frequency = ChoreFrequency.WEEKLY  # Default frequency

        chore = ChoreORM(
            household_id=household_id,
            name=chore_data.name,
            description=chore_data.description,
            icon=chore_data.icon,
            chore_type=chore_data.chore_type.value,
            points=chore_data.points,
            duration_days=chore_data.duration_days,
            frequency=chore_data.frequency.value if chore_data.frequency else None,
            is_prebuilt=False,
        )

        self.db.add(chore)
        await self.db.commit()
        await self.db.refresh(chore)

        return chore

    async def update_chore(
        self,
        chore_id: UUID,
        household_id: UUID,
        update_data: ChoreUpdate
    ) -> ChoreORM:
        """Update an existing chore."""
        chore = await self.get_by_id(chore_id)

        if not chore:
            raise NotFoundException("Chore not found")

        if chore.household_id != household_id:
            raise ForbiddenException("Chore does not belong to this household")

        update_dict = update_data.model_dump(exclude_unset=True)

        # Handle enum conversion for frequency
        if 'frequency' in update_dict and update_dict['frequency']:
            update_dict['frequency'] = update_dict['frequency'].value

        for key, value in update_dict.items():
            if hasattr(chore, key):
                setattr(chore, key, value)

        await self.db.commit()
        await self.db.refresh(chore)

        return chore

    async def delete_chore(self, chore_id: UUID, household_id: UUID) -> bool:
        """Delete (deactivate) a chore."""
        chore = await self.get_by_id(chore_id)

        if not chore:
            raise NotFoundException("Chore not found")

        if chore.household_id != household_id:
            raise ForbiddenException("Chore does not belong to this household")

        chore.is_active = False
        await self.db.commit()

        return True

    async def import_prebuilt_chores(
        self,
        household_id: UUID,
        prebuilt_ids: list[UUID]
    ) -> list[ChoreORM]:
        """Import prebuilt chores into a household."""
        # Get prebuilt chores
        result = await self.db.execute(
            select(PrebuiltChoreORM).where(PrebuiltChoreORM.id.in_(prebuilt_ids))
        )
        prebuilt_chores = result.scalars().all()

        imported = []
        for prebuilt in prebuilt_chores:
            # Determine chore type based on frequency
            chore_type = ChoreType.REGULAR if prebuilt.suggested_frequency else ChoreType.IRREGULAR

            chore = ChoreORM(
                household_id=household_id,
                name=prebuilt.name,
                description=prebuilt.description,
                icon=prebuilt.icon,
                chore_type=chore_type.value,
                points=prebuilt.suggested_points,
                frequency=prebuilt.suggested_frequency,
                is_prebuilt=True,
            )
            self.db.add(chore)
            imported.append(chore)

        await self.db.commit()

        for chore in imported:
            await self.db.refresh(chore)

        return imported
