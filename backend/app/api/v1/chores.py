from uuid import UUID
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from ...db.session import get_db
from ...models.user import UserORM
from ...models.household import HouseholdMemberORM
from ...models.chore import (
    ChoreCreate, ChoreUpdate, ChoreResponse, ChoreType,
    PrebuiltChore, ChoreAssignmentCreate, ChoreAssignmentResponse
)
from ...services.chore_service import ChoreService
from ...services.assignment_service import AssignmentService
from ...core.exceptions import NotFoundException, ForbiddenException
from ..deps import get_current_user, get_household_member, get_household_admin

router = APIRouter()


class ImportPrebuiltRequest(BaseModel):
    """Request to import prebuilt chores."""
    prebuilt_ids: list[UUID]


@router.get("/prebuilt", response_model=list[PrebuiltChore])
async def get_prebuilt_chores(
    current_user: UserORM = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get all prebuilt chore templates."""
    chore_service = ChoreService(db)
    chores = await chore_service.get_prebuilt_chores()
    return [PrebuiltChore.model_validate(c) for c in chores]


@router.get("/households/{household_id}", response_model=list[ChoreResponse])
async def get_household_chores(
    household_id: UUID,
    chore_type: Optional[ChoreType] = Query(None),
    active_only: bool = Query(True),
    member: HouseholdMemberORM = Depends(get_household_member),
    db: AsyncSession = Depends(get_db)
):
    """Get all chores for a household."""
    chore_service = ChoreService(db)
    chores = await chore_service.get_household_chores(
        household_id=household_id,
        active_only=active_only,
        chore_type=chore_type
    )
    return [ChoreResponse.model_validate(c) for c in chores]


@router.post("/households/{household_id}", response_model=ChoreResponse, status_code=status.HTTP_201_CREATED)
async def create_chore(
    household_id: UUID,
    chore_data: ChoreCreate,
    member: HouseholdMemberORM = Depends(get_household_admin),
    db: AsyncSession = Depends(get_db)
):
    """Create a new chore (admin only)."""
    chore_service = ChoreService(db)
    chore = await chore_service.create_chore(
        household_id=household_id,
        chore_data=chore_data
    )
    return ChoreResponse.model_validate(chore)


@router.post("/households/{household_id}/import-prebuilt", response_model=list[ChoreResponse])
async def import_prebuilt_chores(
    household_id: UUID,
    import_data: ImportPrebuiltRequest,
    member: HouseholdMemberORM = Depends(get_household_admin),
    db: AsyncSession = Depends(get_db)
):
    """Import prebuilt chores into a household (admin only)."""
    chore_service = ChoreService(db)
    chores = await chore_service.import_prebuilt_chores(
        household_id=household_id,
        prebuilt_ids=import_data.prebuilt_ids
    )
    return [ChoreResponse.model_validate(c) for c in chores]


@router.get("/households/{household_id}/{chore_id}", response_model=ChoreResponse)
async def get_chore(
    household_id: UUID,
    chore_id: UUID,
    member: HouseholdMemberORM = Depends(get_household_member),
    db: AsyncSession = Depends(get_db)
):
    """Get a specific chore."""
    chore_service = ChoreService(db)
    chore = await chore_service.get_by_id(chore_id)

    if not chore or chore.household_id != household_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chore not found")

    return ChoreResponse.model_validate(chore)


@router.patch("/households/{household_id}/{chore_id}", response_model=ChoreResponse)
async def update_chore(
    household_id: UUID,
    chore_id: UUID,
    update_data: ChoreUpdate,
    member: HouseholdMemberORM = Depends(get_household_admin),
    db: AsyncSession = Depends(get_db)
):
    """Update a chore (admin only)."""
    chore_service = ChoreService(db)

    try:
        chore = await chore_service.update_chore(
            chore_id=chore_id,
            household_id=household_id,
            update_data=update_data
        )
        return ChoreResponse.model_validate(chore)
    except NotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=e.message)
    except ForbiddenException as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=e.message)


@router.delete("/households/{household_id}/{chore_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_chore(
    household_id: UUID,
    chore_id: UUID,
    member: HouseholdMemberORM = Depends(get_household_admin),
    db: AsyncSession = Depends(get_db)
):
    """Delete a chore (admin only)."""
    chore_service = ChoreService(db)

    try:
        await chore_service.delete_chore(chore_id=chore_id, household_id=household_id)
    except NotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=e.message)
    except ForbiddenException as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=e.message)


@router.post("/{chore_id}/assignments", response_model=list[ChoreAssignmentResponse])
async def create_assignments(
    chore_id: UUID,
    assignment_data: ChoreAssignmentCreate,
    current_user: UserORM = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create chore assignments."""
    assignment_service = AssignmentService(db)
    chore_service = ChoreService(db)

    # Get chore to verify household access
    chore = await chore_service.get_by_id(chore_id)
    if not chore:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chore not found")

    assignments = await assignment_service.create_assignments(
        chore_id=chore_id,
        member_ids=assignment_data.member_ids,
        start_date=assignment_data.start_date,
        end_date=assignment_data.end_date,
        rotation=assignment_data.rotation
    )

    return [
        ChoreAssignmentResponse(
            id=a.id,
            chore_id=a.chore_id,
            member_id=a.member_id,
            start_date=a.start_date,
            end_date=a.end_date,
            rotation_order=a.rotation_order,
            is_current=a.is_current,
            status=a.status,
            created_at=a.created_at,
            chore_name=chore.name,
            chore_icon=chore.icon,
            chore_points=chore.points
        )
        for a in assignments
    ]
