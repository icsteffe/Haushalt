import secrets
import string
from typing import Optional, Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from ..models.household import (
    HouseholdORM, HouseholdMemberORM, MemberRole,
    HouseholdCreate, HouseholdUpdate
)
from ..core.security import verify_password, get_password_hash
from ..core.exceptions import NotFoundException, BadRequestException, ForbiddenException
from .base import BaseService


def generate_invite_code(length: int = 8) -> str:
    """Generate a random alphanumeric invite code."""
    alphabet = string.ascii_uppercase + string.digits
    return ''.join(secrets.choice(alphabet) for _ in range(length))


class HouseholdService(BaseService[HouseholdORM]):
    """Service for household operations."""

    def __init__(self, db: AsyncSession):
        super().__init__(db)

    async def get_by_id(self, id: UUID) -> Optional[HouseholdORM]:
        """Get household by ID with members."""
        result = await self.db.execute(
            select(HouseholdORM)
            .options(selectinload(HouseholdORM.members))
            .where(HouseholdORM.id == id)
        )
        return result.scalar_one_or_none()

    async def get_by_invite_code(self, invite_code: str) -> Optional[HouseholdORM]:
        """Get household by invite code."""
        result = await self.db.execute(
            select(HouseholdORM).where(HouseholdORM.invite_code == invite_code.upper())
        )
        return result.scalar_one_or_none()

    async def create(self, data: dict[str, Any]) -> HouseholdORM:
        """Create a new household."""
        household = HouseholdORM(**data)
        self.db.add(household)
        await self.db.commit()
        await self.db.refresh(household)
        return household

    async def update(self, id: UUID, data: dict[str, Any]) -> Optional[HouseholdORM]:
        """Update a household."""
        household = await self.get_by_id(id)
        if not household:
            raise NotFoundException("Household not found")

        for key, value in data.items():
            if value is not None and hasattr(household, key):
                setattr(household, key, value)

        await self.db.commit()
        await self.db.refresh(household)
        return household

    async def delete(self, id: UUID) -> bool:
        """Delete a household and all its data."""
        household = await self.get_by_id(id)
        if not household:
            return False

        await self.db.delete(household)
        await self.db.commit()
        return True

    async def create_household(
        self,
        user_id: UUID,
        household_data: HouseholdCreate
    ) -> tuple[HouseholdORM, HouseholdMemberORM]:
        """Create a new household with the user as admin."""
        # Generate unique invite code
        invite_code = generate_invite_code()
        while await self.get_by_invite_code(invite_code):
            invite_code = generate_invite_code()

        # Create household
        household = HouseholdORM(
            name=household_data.name,
            invite_code=invite_code,
            skip_password_hash=get_password_hash(household_data.skip_password),
        )
        self.db.add(household)
        await self.db.flush()

        # Add creator as admin
        member = HouseholdMemberORM(
            household_id=household.id,
            user_id=user_id,
            role=MemberRole.ADMIN.value,
        )
        self.db.add(member)

        await self.db.commit()
        await self.db.refresh(household)
        await self.db.refresh(member)

        return household, member

    async def join_household(
        self,
        user_id: UUID,
        invite_code: str
    ) -> HouseholdMemberORM:
        """Join a household using invite code."""
        household = await self.get_by_invite_code(invite_code)
        if not household:
            raise NotFoundException("Invalid invite code")

        # Check if already a member
        existing = await self.get_member(household.id, user_id)
        if existing:
            if existing.is_active:
                raise BadRequestException("Already a member of this household")
            # Reactivate membership
            existing.is_active = True
            await self.db.commit()
            await self.db.refresh(existing)
            return existing

        # Add as member
        member = HouseholdMemberORM(
            household_id=household.id,
            user_id=user_id,
            role=MemberRole.MEMBER.value,
        )
        self.db.add(member)
        await self.db.commit()
        await self.db.refresh(member)

        return member

    async def leave_household(self, household_id: UUID, user_id: UUID) -> bool:
        """Leave a household."""
        member = await self.get_member(household_id, user_id)
        if not member or not member.is_active:
            raise NotFoundException("Not a member of this household")

        # Check if admin and only admin
        if member.role == MemberRole.ADMIN.value:
            admins = await self._count_admins(household_id)
            if admins <= 1:
                raise BadRequestException(
                    "Cannot leave: you are the only admin. "
                    "Promote another member to admin first or delete the household."
                )

        member.is_active = False
        await self.db.commit()
        return True

    async def get_member(
        self,
        household_id: UUID,
        user_id: UUID
    ) -> Optional[HouseholdMemberORM]:
        """Get a specific household member."""
        result = await self.db.execute(
            select(HouseholdMemberORM).where(
                HouseholdMemberORM.household_id == household_id,
                HouseholdMemberORM.user_id == user_id
            )
        )
        return result.scalar_one_or_none()

    async def get_member_by_id(self, member_id: UUID) -> Optional[HouseholdMemberORM]:
        """Get member by member ID."""
        result = await self.db.execute(
            select(HouseholdMemberORM)
            .options(selectinload(HouseholdMemberORM.user))
            .where(HouseholdMemberORM.id == member_id)
        )
        return result.scalar_one_or_none()

    async def get_household_members(
        self,
        household_id: UUID,
        active_only: bool = True
    ) -> list[HouseholdMemberORM]:
        """Get all members of a household."""
        query = (
            select(HouseholdMemberORM)
            .options(selectinload(HouseholdMemberORM.user))
            .where(HouseholdMemberORM.household_id == household_id)
        )

        if active_only:
            query = query.where(HouseholdMemberORM.is_active == True)

        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def update_member_role(
        self,
        household_id: UUID,
        member_id: UUID,
        new_role: MemberRole,
        admin_user_id: UUID
    ) -> HouseholdMemberORM:
        """Update a member's role (admin only)."""
        # Verify admin
        admin_member = await self.get_member(household_id, admin_user_id)
        if not admin_member or admin_member.role != MemberRole.ADMIN.value:
            raise ForbiddenException("Admin privileges required")

        # Get target member
        member = await self.get_member_by_id(member_id)
        if not member or member.household_id != household_id:
            raise NotFoundException("Member not found")

        # Prevent demoting self if only admin
        if (
            str(member.user_id) == str(admin_user_id) and
            new_role == MemberRole.MEMBER and
            await self._count_admins(household_id) <= 1
        ):
            raise BadRequestException("Cannot demote: you are the only admin")

        member.role = new_role.value
        await self.db.commit()
        await self.db.refresh(member)

        return member

    async def remove_member(
        self,
        household_id: UUID,
        member_id: UUID,
        admin_user_id: UUID
    ) -> bool:
        """Remove a member from household (admin only)."""
        admin_member = await self.get_member(household_id, admin_user_id)
        if not admin_member or admin_member.role != MemberRole.ADMIN.value:
            raise ForbiddenException("Admin privileges required")

        member = await self.get_member_by_id(member_id)
        if not member or member.household_id != household_id:
            raise NotFoundException("Member not found")

        # Prevent removing self
        if str(member.user_id) == str(admin_user_id):
            raise BadRequestException("Cannot remove yourself. Use leave instead.")

        member.is_active = False
        await self.db.commit()
        return True

    async def regenerate_invite_code(
        self,
        household_id: UUID,
        admin_user_id: UUID
    ) -> str:
        """Regenerate household invite code (admin only)."""
        admin_member = await self.get_member(household_id, admin_user_id)
        if not admin_member or admin_member.role != MemberRole.ADMIN.value:
            raise ForbiddenException("Admin privileges required")

        household = await self.get_by_id(household_id)
        if not household:
            raise NotFoundException("Household not found")

        # Generate new unique code
        new_code = generate_invite_code()
        while await self.get_by_invite_code(new_code):
            new_code = generate_invite_code()

        household.invite_code = new_code
        await self.db.commit()

        return new_code

    async def update_skip_password(
        self,
        household_id: UUID,
        current_password: str,
        new_password: str,
        admin_user_id: UUID
    ) -> bool:
        """Update skip password (admin only)."""
        admin_member = await self.get_member(household_id, admin_user_id)
        if not admin_member or admin_member.role != MemberRole.ADMIN.value:
            raise ForbiddenException("Admin privileges required")

        household = await self.get_by_id(household_id)
        if not household:
            raise NotFoundException("Household not found")

        # Verify current password
        if not verify_password(current_password, household.skip_password_hash):
            raise BadRequestException("Current password is incorrect")

        household.skip_password_hash = get_password_hash(new_password)
        await self.db.commit()

        return True

    async def verify_skip_password(
        self,
        household_id: UUID,
        password: str
    ) -> bool:
        """Verify skip password."""
        household = await self.get_by_id(household_id)
        if not household:
            raise NotFoundException("Household not found")

        return verify_password(password, household.skip_password_hash)

    async def _count_admins(self, household_id: UUID) -> int:
        """Count active admins in a household."""
        result = await self.db.execute(
            select(HouseholdMemberORM).where(
                HouseholdMemberORM.household_id == household_id,
                HouseholdMemberORM.role == MemberRole.ADMIN.value,
                HouseholdMemberORM.is_active == True
            )
        )
        return len(result.scalars().all())
