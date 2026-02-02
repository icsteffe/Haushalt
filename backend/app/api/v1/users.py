from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from ...db.session import get_db
from ...models.user import UserORM, UserUpdate, UserResponse
from ...models.household import HouseholdResponse
from ...services.user_service import UserService
from ..deps import get_current_user

router = APIRouter()


class UserHouseholdsResponse(BaseModel):
    """Response containing user's households."""
    households: list[HouseholdResponse]


@router.get("/me", response_model=UserResponse)
async def get_current_user_profile(
    current_user: UserORM = Depends(get_current_user)
):
    """Get current user's profile."""
    return UserResponse.model_validate(current_user)


@router.patch("/me", response_model=UserResponse)
async def update_current_user_profile(
    update_data: UserUpdate,
    current_user: UserORM = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update current user's profile."""
    user_service = UserService(db)
    updated_user = await user_service.update_profile(current_user.id, update_data)
    return UserResponse.model_validate(updated_user)


@router.delete("/me", status_code=status.HTTP_204_NO_CONTENT)
async def delete_current_user(
    current_user: UserORM = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Deactivate current user's account."""
    user_service = UserService(db)
    await user_service.delete(current_user.id)


@router.get("/me/households", response_model=UserHouseholdsResponse)
async def get_user_households(
    current_user: UserORM = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get all households the current user is a member of."""
    user_service = UserService(db)
    memberships = await user_service.get_user_households(current_user.id)

    households = [
        HouseholdResponse.model_validate(m.household)
        for m in memberships
    ]

    return UserHouseholdsResponse(households=households)
