from datetime import date, datetime, timedelta
from typing import Optional
from uuid import UUID

from sqlalchemy import select, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from ..models.chore import (
    ChoreORM, ChoreAssignmentORM, ChoreCompletionORM, ChoreSkipORM,
    AssignmentStatus, ChoreType, ChoreFrequency
)
from ..models.household import HouseholdMemberORM
from ..core.exceptions import NotFoundException, BadRequestException, ForbiddenException
from .household_service import HouseholdService


class AssignmentService:
    """Service for chore assignment operations."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.household_service = HouseholdService(db)

    async def get_by_id(self, assignment_id: UUID) -> Optional[ChoreAssignmentORM]:
        """Get assignment by ID with related data."""
        result = await self.db.execute(
            select(ChoreAssignmentORM)
            .options(
                selectinload(ChoreAssignmentORM.chore),
                selectinload(ChoreAssignmentORM.member).selectinload(HouseholdMemberORM.user),
                selectinload(ChoreAssignmentORM.completions),
                selectinload(ChoreAssignmentORM.skips)
            )
            .where(ChoreAssignmentORM.id == assignment_id)
        )
        return result.scalar_one_or_none()

    async def create_assignments(
        self,
        chore_id: UUID,
        member_ids: list[UUID],
        start_date: date,
        end_date: Optional[date] = None,
        rotation: bool = False
    ) -> list[ChoreAssignmentORM]:
        """Create chore assignments for members."""
        # Get chore
        result = await self.db.execute(
            select(ChoreORM).where(ChoreORM.id == chore_id)
        )
        chore = result.scalar_one_or_none()
        if not chore:
            raise NotFoundException("Chore not found")

        # Validate members belong to household
        members_result = await self.db.execute(
            select(HouseholdMemberORM).where(
                HouseholdMemberORM.id.in_(member_ids),
                HouseholdMemberORM.household_id == chore.household_id,
                HouseholdMemberORM.is_active == True
            )
        )
        valid_members = list(members_result.scalars().all())

        if len(valid_members) != len(member_ids):
            raise BadRequestException("One or more members not found or inactive")

        # Deactivate existing current assignments for this chore
        await self.db.execute(
            select(ChoreAssignmentORM)
            .where(
                ChoreAssignmentORM.chore_id == chore_id,
                ChoreAssignmentORM.is_current == True
            )
        )

        assignments = []
        for i, member_id in enumerate(member_ids):
            assignment = ChoreAssignmentORM(
                chore_id=chore_id,
                member_id=member_id,
                start_date=start_date,
                end_date=end_date,
                rotation_order=i if rotation else None,
                is_current=True,
                status=AssignmentStatus.PENDING.value,
            )
            self.db.add(assignment)
            assignments.append(assignment)

        await self.db.commit()

        for assignment in assignments:
            await self.db.refresh(assignment)

        return assignments

    async def get_household_assignments(
        self,
        household_id: UUID,
        status: Optional[AssignmentStatus] = None,
        member_id: Optional[UUID] = None,
        current_only: bool = True
    ) -> list[ChoreAssignmentORM]:
        """Get all assignments for a household."""
        query = (
            select(ChoreAssignmentORM)
            .join(ChoreORM)
            .options(
                selectinload(ChoreAssignmentORM.chore),
                selectinload(ChoreAssignmentORM.member).selectinload(HouseholdMemberORM.user)
            )
            .where(ChoreORM.household_id == household_id)
        )

        if current_only:
            query = query.where(ChoreAssignmentORM.is_current == True)

        if status:
            query = query.where(ChoreAssignmentORM.status == status.value)

        if member_id:
            query = query.where(ChoreAssignmentORM.member_id == member_id)

        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def get_my_assignments(
        self,
        household_id: UUID,
        user_id: UUID
    ) -> list[ChoreAssignmentORM]:
        """Get current user's assignments in a household."""
        # Get user's member record
        member = await self.household_service.get_member(household_id, user_id)
        if not member:
            raise NotFoundException("Not a member of this household")

        return await self.get_household_assignments(
            household_id=household_id,
            member_id=member.id,
            current_only=True
        )

    async def get_due_today(self, household_id: UUID) -> list[ChoreAssignmentORM]:
        """Get assignments due today."""
        today = date.today()

        query = (
            select(ChoreAssignmentORM)
            .join(ChoreORM)
            .options(
                selectinload(ChoreAssignmentORM.chore),
                selectinload(ChoreAssignmentORM.member).selectinload(HouseholdMemberORM.user)
            )
            .where(
                ChoreORM.household_id == household_id,
                ChoreAssignmentORM.is_current == True,
                ChoreAssignmentORM.status == AssignmentStatus.PENDING.value,
                or_(
                    ChoreAssignmentORM.end_date == today,
                    and_(
                        ChoreAssignmentORM.end_date.is_(None),
                        ChoreAssignmentORM.start_date == today
                    )
                )
            )
        )

        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def get_overdue(self, household_id: UUID) -> list[ChoreAssignmentORM]:
        """Get overdue assignments."""
        today = date.today()

        query = (
            select(ChoreAssignmentORM)
            .join(ChoreORM)
            .options(
                selectinload(ChoreAssignmentORM.chore),
                selectinload(ChoreAssignmentORM.member).selectinload(HouseholdMemberORM.user)
            )
            .where(
                ChoreORM.household_id == household_id,
                ChoreAssignmentORM.is_current == True,
                ChoreAssignmentORM.status.in_([
                    AssignmentStatus.PENDING.value,
                    AssignmentStatus.OVERDUE.value
                ]),
                ChoreAssignmentORM.end_date < today
            )
        )

        result = await self.db.execute(query)
        assignments = list(result.scalars().all())

        # Update status to overdue if needed
        for assignment in assignments:
            if assignment.status != AssignmentStatus.OVERDUE.value:
                assignment.status = AssignmentStatus.OVERDUE.value

        if assignments:
            await self.db.commit()

        return assignments

    async def get_completed_this_week(
        self,
        household_id: UUID,
        member_id: Optional[UUID] = None
    ) -> list[ChoreAssignmentORM]:
        """Get assignments completed this week."""
        today = date.today()
        week_start = today - timedelta(days=today.weekday())

        query = (
            select(ChoreAssignmentORM)
            .join(ChoreORM)
            .join(ChoreCompletionORM)
            .options(
                selectinload(ChoreAssignmentORM.chore),
                selectinload(ChoreAssignmentORM.member).selectinload(HouseholdMemberORM.user),
                selectinload(ChoreAssignmentORM.completions)
            )
            .where(
                ChoreORM.household_id == household_id,
                ChoreAssignmentORM.status == AssignmentStatus.COMPLETED.value,
                ChoreCompletionORM.completed_at >= datetime.combine(week_start, datetime.min.time())
            )
        )

        if member_id:
            query = query.where(ChoreAssignmentORM.member_id == member_id)

        result = await self.db.execute(query)
        return list(result.scalars().unique().all())

    async def complete_assignment(
        self,
        assignment_id: UUID,
        member_id: UUID,
        notes: Optional[str] = None
    ) -> tuple[ChoreAssignmentORM, ChoreCompletionORM, int]:
        """Complete a chore assignment. Returns assignment, completion, and points earned."""
        assignment = await self.get_by_id(assignment_id)

        if not assignment:
            raise NotFoundException("Assignment not found")

        if str(assignment.member_id) != str(member_id):
            raise ForbiddenException("You can only complete your own assignments")

        if assignment.status in [AssignmentStatus.COMPLETED.value, AssignmentStatus.SKIPPED.value]:
            raise BadRequestException("Assignment already completed or skipped")

        # Get points from chore
        points_earned = assignment.chore.points

        # Create completion record
        completion = ChoreCompletionORM(
            assignment_id=assignment_id,
            member_id=member_id,
            points_earned=points_earned,
            notes=notes,
        )
        self.db.add(completion)

        # Update assignment status
        assignment.status = AssignmentStatus.COMPLETED.value

        # Update member points
        member_result = await self.db.execute(
            select(HouseholdMemberORM).where(HouseholdMemberORM.id == member_id)
        )
        member = member_result.scalar_one()
        member.total_points += points_earned
        member.weekly_points += points_earned
        member.monthly_points += points_earned

        await self.db.commit()
        await self.db.refresh(assignment)
        await self.db.refresh(completion)

        return assignment, completion, points_earned

    async def skip_assignment(
        self,
        assignment_id: UUID,
        member_id: UUID,
        password: str,
        reason: Optional[str] = None
    ) -> ChoreAssignmentORM:
        """Skip a chore assignment (requires skip password)."""
        assignment = await self.get_by_id(assignment_id)

        if not assignment:
            raise NotFoundException("Assignment not found")

        if assignment.status in [AssignmentStatus.COMPLETED.value, AssignmentStatus.SKIPPED.value]:
            raise BadRequestException("Assignment already completed or skipped")

        # Verify skip password
        household_id = assignment.chore.household_id
        if not await self.household_service.verify_skip_password(household_id, password):
            raise ForbiddenException("Invalid skip password")

        # Create skip record
        skip = ChoreSkipORM(
            assignment_id=assignment_id,
            skipped_by_id=member_id,
            reason=reason,
        )
        self.db.add(skip)

        # Update assignment status
        assignment.status = AssignmentStatus.SKIPPED.value

        await self.db.commit()
        await self.db.refresh(assignment)

        return assignment

    async def toggle_regular_chore(
        self,
        assignment_id: UUID,
        member_id: UUID
    ) -> tuple[ChoreAssignmentORM, Optional[ChoreCompletionORM], int]:
        """Toggle a regular chore between pending and completed."""
        assignment = await self.get_by_id(assignment_id)

        if not assignment:
            raise NotFoundException("Assignment not found")

        if str(assignment.member_id) != str(member_id):
            raise ForbiddenException("You can only toggle your own assignments")

        if assignment.chore.chore_type != ChoreType.REGULAR.value:
            raise BadRequestException("Only regular chores can be toggled")

        points_change = 0

        if assignment.status == AssignmentStatus.COMPLETED.value:
            # Uncomplete - remove most recent completion
            if assignment.completions:
                latest = max(assignment.completions, key=lambda c: c.completed_at)
                points_change = -latest.points_earned
                await self.db.delete(latest)

            assignment.status = AssignmentStatus.PENDING.value
            completion = None
        else:
            # Complete
            points_change = assignment.chore.points
            completion = ChoreCompletionORM(
                assignment_id=assignment_id,
                member_id=member_id,
                points_earned=points_change,
            )
            self.db.add(completion)
            assignment.status = AssignmentStatus.COMPLETED.value

        # Update member points
        if points_change != 0:
            member_result = await self.db.execute(
                select(HouseholdMemberORM).where(HouseholdMemberORM.id == member_id)
            )
            member = member_result.scalar_one()
            member.total_points += points_change
            member.weekly_points += points_change
            member.monthly_points += points_change

        await self.db.commit()
        await self.db.refresh(assignment)

        if completion:
            await self.db.refresh(completion)

        return assignment, completion, points_change
