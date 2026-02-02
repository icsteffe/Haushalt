from datetime import date, datetime, timedelta
from typing import Optional
from uuid import UUID

from sqlalchemy import select, func, desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from ..models.household import HouseholdMemberORM
from ..models.chore import ChoreCompletionORM, ChoreAssignmentORM, ChoreORM
from ..core.exceptions import NotFoundException


class PointsService:
    """Service for points and leaderboard operations."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_leaderboard(
        self,
        household_id: UUID,
        period: str = "weekly"
    ) -> list[dict]:
        """Get leaderboard for a household."""
        query = (
            select(HouseholdMemberORM)
            .options(selectinload(HouseholdMemberORM.user))
            .where(
                HouseholdMemberORM.household_id == household_id,
                HouseholdMemberORM.is_active == True
            )
        )

        # Sort by appropriate points field
        if period == "weekly":
            query = query.order_by(desc(HouseholdMemberORM.weekly_points))
        elif period == "monthly":
            query = query.order_by(desc(HouseholdMemberORM.monthly_points))
        else:  # all-time
            query = query.order_by(desc(HouseholdMemberORM.total_points))

        result = await self.db.execute(query)
        members = list(result.scalars().all())

        leaderboard = []
        for rank, member in enumerate(members, start=1):
            if period == "weekly":
                points = member.weekly_points
            elif period == "monthly":
                points = member.monthly_points
            else:
                points = member.total_points

            leaderboard.append({
                "rank": rank,
                "member_id": str(member.id),
                "user_id": str(member.user_id),
                "display_name": member.user.display_name,
                "avatar_url": member.user.avatar_url,
                "points": points,
            })

        return leaderboard

    async def get_member_points_history(
        self,
        member_id: UUID,
        days: int = 30
    ) -> list[dict]:
        """Get points history for a member."""
        since = datetime.utcnow() - timedelta(days=days)

        result = await self.db.execute(
            select(ChoreCompletionORM)
            .options(
                selectinload(ChoreCompletionORM.assignment)
                .selectinload(ChoreAssignmentORM.chore)
            )
            .where(
                ChoreCompletionORM.member_id == member_id,
                ChoreCompletionORM.completed_at >= since
            )
            .order_by(desc(ChoreCompletionORM.completed_at))
        )

        completions = result.scalars().all()

        history = []
        for completion in completions:
            history.append({
                "id": str(completion.id),
                "chore_name": completion.assignment.chore.name if completion.assignment else "Unknown",
                "points_earned": completion.points_earned,
                "completed_at": completion.completed_at.isoformat(),
            })

        return history

    async def get_household_stats(self, household_id: UUID) -> dict:
        """Get statistics for a household."""
        today = date.today()
        week_start = today - timedelta(days=today.weekday())
        month_start = today.replace(day=1)

        # Get member count
        members_result = await self.db.execute(
            select(func.count(HouseholdMemberORM.id)).where(
                HouseholdMemberORM.household_id == household_id,
                HouseholdMemberORM.is_active == True
            )
        )
        member_count = members_result.scalar()

        # Get chore count
        chores_result = await self.db.execute(
            select(func.count(ChoreORM.id)).where(
                ChoreORM.household_id == household_id,
                ChoreORM.is_active == True
            )
        )
        chore_count = chores_result.scalar()

        # Get total points earned this week
        week_points_result = await self.db.execute(
            select(func.sum(HouseholdMemberORM.weekly_points)).where(
                HouseholdMemberORM.household_id == household_id,
                HouseholdMemberORM.is_active == True
            )
        )
        weekly_points = week_points_result.scalar() or 0

        # Get completions this week
        completions_result = await self.db.execute(
            select(func.count(ChoreCompletionORM.id))
            .join(ChoreAssignmentORM)
            .join(ChoreORM)
            .where(
                ChoreORM.household_id == household_id,
                ChoreCompletionORM.completed_at >= datetime.combine(week_start, datetime.min.time())
            )
        )
        completions_this_week = completions_result.scalar() or 0

        return {
            "member_count": member_count,
            "chore_count": chore_count,
            "weekly_points_total": weekly_points,
            "completions_this_week": completions_this_week,
        }

    async def reset_weekly_points(self, household_id: UUID) -> int:
        """Reset weekly points for all members in a household. Returns count of members reset."""
        result = await self.db.execute(
            select(HouseholdMemberORM).where(
                HouseholdMemberORM.household_id == household_id,
                HouseholdMemberORM.is_active == True
            )
        )
        members = list(result.scalars().all())

        for member in members:
            member.weekly_points = 0

        await self.db.commit()
        return len(members)

    async def reset_monthly_points(self, household_id: UUID) -> int:
        """Reset monthly points for all members in a household. Returns count of members reset."""
        result = await self.db.execute(
            select(HouseholdMemberORM).where(
                HouseholdMemberORM.household_id == household_id,
                HouseholdMemberORM.is_active == True
            )
        )
        members = list(result.scalars().all())

        for member in members:
            member.monthly_points = 0

        await self.db.commit()
        return len(members)

    async def award_bonus_points(
        self,
        member_id: UUID,
        points: int,
        reason: str
    ) -> int:
        """Award bonus points to a member. Returns new total."""
        result = await self.db.execute(
            select(HouseholdMemberORM).where(HouseholdMemberORM.id == member_id)
        )
        member = result.scalar_one_or_none()

        if not member:
            raise NotFoundException("Member not found")

        member.total_points += points
        member.weekly_points += points
        member.monthly_points += points

        await self.db.commit()

        return member.total_points
