from typing import Optional
from uuid import UUID

from fastapi import Depends, HTTPException, status, Header, Query
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession

from ..db.session import get_db
from ..models.user import UserORM
from ..models.household import HouseholdMemberORM, MemberRole
from ..services.auth_service import AuthService
from ..services.household_service import HouseholdService
from ..core.exceptions import UnauthorizedException, ForbiddenException

security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db)
) -> UserORM:
    """Dependency to get the current authenticated user."""
    token = credentials.credentials
    auth_service = AuthService(db)

    try:
        user = await auth_service.get_current_user(token)
        return user
    except UnauthorizedException as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e.message),
            headers={"WWW-Authenticate": "Bearer"},
        )


async def get_current_member(
    household_id: UUID,
    current_user: UserORM = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> HouseholdMemberORM:
    """Dependency to get the current user's membership in a household."""
    household_service = HouseholdService(db)
    member = await household_service.get_member(household_id, current_user.id)

    if not member or not member.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not a member of this household"
        )

    return member


async def require_admin(
    member: HouseholdMemberORM = Depends(get_current_member)
) -> HouseholdMemberORM:
    """Dependency to require admin role."""
    if member.role != MemberRole.ADMIN.value:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin privileges required"
        )
    return member


class HouseholdMemberDep:
    """Callable dependency for getting household member with dynamic household_id."""

    def __init__(self, require_admin: bool = False):
        self.require_admin = require_admin

    async def __call__(
        self,
        household_id: UUID,
        current_user: UserORM = Depends(get_current_user),
        db: AsyncSession = Depends(get_db)
    ) -> HouseholdMemberORM:
        household_service = HouseholdService(db)
        member = await household_service.get_member(household_id, current_user.id)

        if not member or not member.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not a member of this household"
            )

        if self.require_admin and member.role != MemberRole.ADMIN.value:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Admin privileges required"
            )

        return member


# Pre-configured dependencies
get_household_member = HouseholdMemberDep(require_admin=False)
get_household_admin = HouseholdMemberDep(require_admin=True)
