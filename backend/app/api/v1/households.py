from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from ...db.session import get_db
from ...models.user import UserORM
from ...models.household import (
    HouseholdCreate, HouseholdUpdate, HouseholdJoin,
    HouseholdResponse, HouseholdMemberResponse, HouseholdMemberORM,
    MemberRole, SkipPasswordUpdate
)
from ...services.household_service import HouseholdService
from ...core.exceptions import NotFoundException, BadRequestException, ForbiddenException
from ..deps import get_current_user, get_household_member, get_household_admin

router = APIRouter()


class CreateHouseholdResponse(BaseModel):
    """Response for household creation."""
    household: HouseholdResponse
    membership: HouseholdMemberResponse


class InviteCodeResponse(BaseModel):
    """Response containing invite code."""
    invite_code: str


class MemberRoleUpdate(BaseModel):
    """Request to update member role."""
    role: MemberRole


@router.post("", response_model=CreateHouseholdResponse, status_code=status.HTTP_201_CREATED)
async def create_household(
    household_data: HouseholdCreate,
    current_user: UserORM = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a new household. Creator becomes admin."""
    household_service = HouseholdService(db)

    household, member = await household_service.create_household(
        user_id=current_user.id,
        household_data=household_data
    )

    return CreateHouseholdResponse(
        household=HouseholdResponse.model_validate(household),
        membership=HouseholdMemberResponse(
            id=member.id,
            household_id=member.household_id,
            user_id=member.user_id,
            role=MemberRole(member.role),
            total_points=member.total_points,
            weekly_points=member.weekly_points,
            monthly_points=member.monthly_points,
            is_active=member.is_active,
            joined_at=member.joined_at,
            display_name=current_user.display_name,
            avatar_url=current_user.avatar_url
        )
    )


@router.post("/join", response_model=HouseholdMemberResponse)
async def join_household(
    join_data: HouseholdJoin,
    current_user: UserORM = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Join a household using invite code."""
    household_service = HouseholdService(db)

    try:
        member = await household_service.join_household(
            user_id=current_user.id,
            invite_code=join_data.invite_code
        )

        return HouseholdMemberResponse(
            id=member.id,
            household_id=member.household_id,
            user_id=member.user_id,
            role=MemberRole(member.role),
            total_points=member.total_points,
            weekly_points=member.weekly_points,
            monthly_points=member.monthly_points,
            is_active=member.is_active,
            joined_at=member.joined_at,
            display_name=current_user.display_name,
            avatar_url=current_user.avatar_url
        )
    except NotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=e.message)
    except BadRequestException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=e.message)


@router.get("/{household_id}", response_model=HouseholdResponse)
async def get_household(
    household_id: UUID,
    member: HouseholdMemberORM = Depends(get_household_member),
    db: AsyncSession = Depends(get_db)
):
    """Get household details."""
    household_service = HouseholdService(db)
    household = await household_service.get_by_id(household_id)

    if not household:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Household not found")

    return HouseholdResponse.model_validate(household)


@router.patch("/{household_id}", response_model=HouseholdResponse)
async def update_household(
    household_id: UUID,
    update_data: HouseholdUpdate,
    member: HouseholdMemberORM = Depends(get_household_admin),
    db: AsyncSession = Depends(get_db)
):
    """Update household settings (admin only)."""
    household_service = HouseholdService(db)

    try:
        household = await household_service.update(
            household_id,
            update_data.model_dump(exclude_unset=True)
        )
        return HouseholdResponse.model_validate(household)
    except NotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=e.message)


@router.delete("/{household_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_household(
    household_id: UUID,
    member: HouseholdMemberORM = Depends(get_household_admin),
    db: AsyncSession = Depends(get_db)
):
    """Delete a household (admin only)."""
    household_service = HouseholdService(db)
    await household_service.delete(household_id)


@router.post("/{household_id}/leave", status_code=status.HTTP_204_NO_CONTENT)
async def leave_household(
    household_id: UUID,
    current_user: UserORM = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Leave a household."""
    household_service = HouseholdService(db)

    try:
        await household_service.leave_household(household_id, current_user.id)
    except NotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=e.message)
    except BadRequestException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=e.message)


@router.get("/{household_id}/members", response_model=list[HouseholdMemberResponse])
async def get_household_members(
    household_id: UUID,
    member: HouseholdMemberORM = Depends(get_household_member),
    db: AsyncSession = Depends(get_db)
):
    """Get all members of a household."""
    household_service = HouseholdService(db)
    members = await household_service.get_household_members(household_id)

    return [
        HouseholdMemberResponse(
            id=m.id,
            household_id=m.household_id,
            user_id=m.user_id,
            role=MemberRole(m.role),
            total_points=m.total_points,
            weekly_points=m.weekly_points,
            monthly_points=m.monthly_points,
            is_active=m.is_active,
            joined_at=m.joined_at,
            display_name=m.user.display_name if m.user else None,
            avatar_url=m.user.avatar_url if m.user else None
        )
        for m in members
    ]


@router.patch("/{household_id}/members/{member_id}", response_model=HouseholdMemberResponse)
async def update_member_role(
    household_id: UUID,
    member_id: UUID,
    role_update: MemberRoleUpdate,
    current_user: UserORM = Depends(get_current_user),
    admin_member: HouseholdMemberORM = Depends(get_household_admin),
    db: AsyncSession = Depends(get_db)
):
    """Update a member's role (admin only)."""
    household_service = HouseholdService(db)

    try:
        member = await household_service.update_member_role(
            household_id=household_id,
            member_id=member_id,
            new_role=role_update.role,
            admin_user_id=current_user.id
        )

        return HouseholdMemberResponse(
            id=member.id,
            household_id=member.household_id,
            user_id=member.user_id,
            role=MemberRole(member.role),
            total_points=member.total_points,
            weekly_points=member.weekly_points,
            monthly_points=member.monthly_points,
            is_active=member.is_active,
            joined_at=member.joined_at,
            display_name=member.user.display_name if member.user else None,
            avatar_url=member.user.avatar_url if member.user else None
        )
    except NotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=e.message)
    except BadRequestException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=e.message)
    except ForbiddenException as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=e.message)


@router.delete("/{household_id}/members/{member_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_member(
    household_id: UUID,
    member_id: UUID,
    current_user: UserORM = Depends(get_current_user),
    admin_member: HouseholdMemberORM = Depends(get_household_admin),
    db: AsyncSession = Depends(get_db)
):
    """Remove a member from household (admin only)."""
    household_service = HouseholdService(db)

    try:
        await household_service.remove_member(
            household_id=household_id,
            member_id=member_id,
            admin_user_id=current_user.id
        )
    except NotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=e.message)
    except BadRequestException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=e.message)
    except ForbiddenException as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=e.message)


@router.post("/{household_id}/regenerate-invite", response_model=InviteCodeResponse)
async def regenerate_invite_code(
    household_id: UUID,
    current_user: UserORM = Depends(get_current_user),
    admin_member: HouseholdMemberORM = Depends(get_household_admin),
    db: AsyncSession = Depends(get_db)
):
    """Regenerate household invite code (admin only)."""
    household_service = HouseholdService(db)

    try:
        new_code = await household_service.regenerate_invite_code(
            household_id=household_id,
            admin_user_id=current_user.id
        )
        return InviteCodeResponse(invite_code=new_code)
    except NotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=e.message)
    except ForbiddenException as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=e.message)


@router.patch("/{household_id}/skip-password", status_code=status.HTTP_204_NO_CONTENT)
async def update_skip_password(
    household_id: UUID,
    password_data: SkipPasswordUpdate,
    current_user: UserORM = Depends(get_current_user),
    admin_member: HouseholdMemberORM = Depends(get_household_admin),
    db: AsyncSession = Depends(get_db)
):
    """Update skip password (admin only)."""
    household_service = HouseholdService(db)

    try:
        await household_service.update_skip_password(
            household_id=household_id,
            current_password=password_data.current_password,
            new_password=password_data.new_password,
            admin_user_id=current_user.id
        )
    except NotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=e.message)
    except BadRequestException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=e.message)
    except ForbiddenException as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=e.message)
