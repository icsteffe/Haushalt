from uuid import UUID
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from ...db.session import get_db
from ...models.household import HouseholdMemberORM
from ...services.points_service import PointsService
from ..deps import get_household_member

router = APIRouter()


class LeaderboardEntry(BaseModel):
    """Leaderboard entry."""
    rank: int
    member_id: str
    user_id: str
    display_name: str
    avatar_url: Optional[str]
    points: int


class PointsHistoryEntry(BaseModel):
    """Points history entry."""
    id: str
    chore_name: str
    points_earned: int
    completed_at: str


class HouseholdStats(BaseModel):
    """Household statistics."""
    member_count: int
    chore_count: int
    weekly_points_total: int
    completions_this_week: int


@router.get("/households/{household_id}/leaderboard", response_model=list[LeaderboardEntry])
async def get_leaderboard(
    household_id: UUID,
    period: str = Query("weekly", regex="^(weekly|monthly|all_time)$"),
    member: HouseholdMemberORM = Depends(get_household_member),
    db: AsyncSession = Depends(get_db)
):
    """Get leaderboard for a household."""
    points_service = PointsService(db)
    leaderboard = await points_service.get_leaderboard(
        household_id=household_id,
        period=period
    )
    return [LeaderboardEntry(**entry) for entry in leaderboard]


@router.get("/households/{household_id}/leaderboard/weekly", response_model=list[LeaderboardEntry])
async def get_weekly_leaderboard(
    household_id: UUID,
    member: HouseholdMemberORM = Depends(get_household_member),
    db: AsyncSession = Depends(get_db)
):
    """Get weekly leaderboard."""
    points_service = PointsService(db)
    leaderboard = await points_service.get_leaderboard(
        household_id=household_id,
        period="weekly"
    )
    return [LeaderboardEntry(**entry) for entry in leaderboard]


@router.get("/households/{household_id}/leaderboard/monthly", response_model=list[LeaderboardEntry])
async def get_monthly_leaderboard(
    household_id: UUID,
    member: HouseholdMemberORM = Depends(get_household_member),
    db: AsyncSession = Depends(get_db)
):
    """Get monthly leaderboard."""
    points_service = PointsService(db)
    leaderboard = await points_service.get_leaderboard(
        household_id=household_id,
        period="monthly"
    )
    return [LeaderboardEntry(**entry) for entry in leaderboard]


@router.get("/households/{household_id}/leaderboard/all-time", response_model=list[LeaderboardEntry])
async def get_all_time_leaderboard(
    household_id: UUID,
    member: HouseholdMemberORM = Depends(get_household_member),
    db: AsyncSession = Depends(get_db)
):
    """Get all-time leaderboard."""
    points_service = PointsService(db)
    leaderboard = await points_service.get_leaderboard(
        household_id=household_id,
        period="all_time"
    )
    return [LeaderboardEntry(**entry) for entry in leaderboard]


@router.get("/households/{household_id}/members/{member_id}/history", response_model=list[PointsHistoryEntry])
async def get_points_history(
    household_id: UUID,
    member_id: UUID,
    days: int = Query(30, ge=1, le=365),
    member: HouseholdMemberORM = Depends(get_household_member),
    db: AsyncSession = Depends(get_db)
):
    """Get points history for a member."""
    points_service = PointsService(db)
    history = await points_service.get_member_points_history(
        member_id=member_id,
        days=days
    )
    return [PointsHistoryEntry(**entry) for entry in history]


@router.get("/households/{household_id}/stats", response_model=HouseholdStats)
async def get_household_stats(
    household_id: UUID,
    member: HouseholdMemberORM = Depends(get_household_member),
    db: AsyncSession = Depends(get_db)
):
    """Get statistics for a household."""
    points_service = PointsService(db)
    stats = await points_service.get_household_stats(household_id)
    return HouseholdStats(**stats)
