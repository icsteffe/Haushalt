from uuid import UUID
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from ...db.session import get_db
from ...models.user import UserORM
from ...models.household import HouseholdMemberORM
from ...models.chore import (
    ChoreAssignmentResponse, AssignmentStatus,
    ChoreCompleteRequest, ChoreSkipRequest, ChoreCompletion
)
from ...services.assignment_service import AssignmentService
from ...services.household_service import HouseholdService
from ...core.exceptions import NotFoundException, BadRequestException, ForbiddenException
from ..deps import get_current_user, get_household_member

router = APIRouter()


class CompleteResponse(BaseModel):
    """Response after completing a chore."""
    assignment: ChoreAssignmentResponse
    completion: ChoreCompletion
    points_earned: int


class ToggleResponse(BaseModel):
    """Response after toggling a regular chore."""
    assignment: ChoreAssignmentResponse
    completion: Optional[ChoreCompletion] = None
    points_change: int


def _build_assignment_response(assignment) -> ChoreAssignmentResponse:
    """Build assignment response from ORM object."""
    return ChoreAssignmentResponse(
        id=assignment.id,
        chore_id=assignment.chore_id,
        member_id=assignment.member_id,
        start_date=assignment.start_date,
        end_date=assignment.end_date,
        rotation_order=assignment.rotation_order,
        is_current=assignment.is_current,
        status=AssignmentStatus(assignment.status),
        created_at=assignment.created_at,
        chore_name=assignment.chore.name if assignment.chore else None,
        chore_icon=assignment.chore.icon if assignment.chore else None,
        chore_points=assignment.chore.points if assignment.chore else None,
        member_name=assignment.member.user.display_name if assignment.member and assignment.member.user else None,
        member_avatar=assignment.member.user.avatar_url if assignment.member and assignment.member.user else None
    )


@router.get("/households/{household_id}", response_model=list[ChoreAssignmentResponse])
async def get_household_assignments(
    household_id: UUID,
    status_filter: Optional[AssignmentStatus] = Query(None, alias="status"),
    member_id: Optional[UUID] = Query(None),
    current_only: bool = Query(True),
    member: HouseholdMemberORM = Depends(get_household_member),
    db: AsyncSession = Depends(get_db)
):
    """Get all assignments for a household."""
    assignment_service = AssignmentService(db)
    assignments = await assignment_service.get_household_assignments(
        household_id=household_id,
        status=status_filter,
        member_id=member_id,
        current_only=current_only
    )
    return [_build_assignment_response(a) for a in assignments]


@router.get("/households/{household_id}/my", response_model=list[ChoreAssignmentResponse])
async def get_my_assignments(
    household_id: UUID,
    current_user: UserORM = Depends(get_current_user),
    member: HouseholdMemberORM = Depends(get_household_member),
    db: AsyncSession = Depends(get_db)
):
    """Get current user's assignments in a household."""
    assignment_service = AssignmentService(db)
    assignments = await assignment_service.get_my_assignments(
        household_id=household_id,
        user_id=current_user.id
    )
    return [_build_assignment_response(a) for a in assignments]


@router.get("/households/{household_id}/due-today", response_model=list[ChoreAssignmentResponse])
async def get_due_today(
    household_id: UUID,
    member: HouseholdMemberORM = Depends(get_household_member),
    db: AsyncSession = Depends(get_db)
):
    """Get assignments due today."""
    assignment_service = AssignmentService(db)
    assignments = await assignment_service.get_due_today(household_id)
    return [_build_assignment_response(a) for a in assignments]


@router.get("/households/{household_id}/overdue", response_model=list[ChoreAssignmentResponse])
async def get_overdue(
    household_id: UUID,
    member: HouseholdMemberORM = Depends(get_household_member),
    db: AsyncSession = Depends(get_db)
):
    """Get overdue assignments."""
    assignment_service = AssignmentService(db)
    assignments = await assignment_service.get_overdue(household_id)
    return [_build_assignment_response(a) for a in assignments]


@router.get("/households/{household_id}/completed", response_model=list[ChoreAssignmentResponse])
async def get_completed_this_week(
    household_id: UUID,
    member_id: Optional[UUID] = Query(None),
    member: HouseholdMemberORM = Depends(get_household_member),
    db: AsyncSession = Depends(get_db)
):
    """Get assignments completed this week."""
    assignment_service = AssignmentService(db)
    assignments = await assignment_service.get_completed_this_week(
        household_id=household_id,
        member_id=member_id
    )
    return [_build_assignment_response(a) for a in assignments]


@router.post("/{assignment_id}/complete", response_model=CompleteResponse)
async def complete_assignment(
    assignment_id: UUID,
    complete_data: ChoreCompleteRequest,
    current_user: UserORM = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Complete a chore assignment."""
    assignment_service = AssignmentService(db)
    household_service = HouseholdService(db)

    # Get assignment to find household
    assignment = await assignment_service.get_by_id(assignment_id)
    if not assignment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assignment not found")

    # Get user's member record
    member = await household_service.get_member(
        assignment.chore.household_id,
        current_user.id
    )
    if not member:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not a member of this household")

    try:
        assignment, completion, points = await assignment_service.complete_assignment(
            assignment_id=assignment_id,
            member_id=member.id,
            notes=complete_data.notes
        )

        return CompleteResponse(
            assignment=_build_assignment_response(assignment),
            completion=ChoreCompletion.model_validate(completion),
            points_earned=points
        )
    except NotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=e.message)
    except BadRequestException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=e.message)
    except ForbiddenException as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=e.message)


@router.post("/{assignment_id}/skip", response_model=ChoreAssignmentResponse)
async def skip_assignment(
    assignment_id: UUID,
    skip_data: ChoreSkipRequest,
    current_user: UserORM = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Skip a chore assignment (requires skip password)."""
    assignment_service = AssignmentService(db)
    household_service = HouseholdService(db)

    # Get assignment to find household
    assignment = await assignment_service.get_by_id(assignment_id)
    if not assignment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assignment not found")

    # Get user's member record
    member = await household_service.get_member(
        assignment.chore.household_id,
        current_user.id
    )
    if not member:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not a member of this household")

    try:
        assignment = await assignment_service.skip_assignment(
            assignment_id=assignment_id,
            member_id=member.id,
            password=skip_data.password,
            reason=skip_data.reason
        )

        return _build_assignment_response(assignment)
    except NotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=e.message)
    except BadRequestException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=e.message)
    except ForbiddenException as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=e.message)


@router.post("/{assignment_id}/toggle", response_model=ToggleResponse)
async def toggle_regular_chore(
    assignment_id: UUID,
    current_user: UserORM = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Toggle a regular chore between pending and completed."""
    assignment_service = AssignmentService(db)
    household_service = HouseholdService(db)

    # Get assignment to find household
    assignment = await assignment_service.get_by_id(assignment_id)
    if not assignment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assignment not found")

    # Get user's member record
    member = await household_service.get_member(
        assignment.chore.household_id,
        current_user.id
    )
    if not member:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not a member of this household")

    try:
        assignment, completion, points_change = await assignment_service.toggle_regular_chore(
            assignment_id=assignment_id,
            member_id=member.id
        )

        return ToggleResponse(
            assignment=_build_assignment_response(assignment),
            completion=ChoreCompletion.model_validate(completion) if completion else None,
            points_change=points_change
        )
    except NotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=e.message)
    except BadRequestException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=e.message)
    except ForbiddenException as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=e.message)
