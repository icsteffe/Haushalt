from enum import Enum
from typing import Any, Optional
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class WSEventType(str, Enum):
    """WebSocket event types."""
    # Connection events
    CONNECTED = "connected"
    DISCONNECTED = "disconnected"

    # Chore events
    CHORE_CREATED = "chore:created"
    CHORE_UPDATED = "chore:updated"
    CHORE_DELETED = "chore:deleted"
    CHORE_COMPLETED = "chore:completed"
    CHORE_SKIPPED = "chore:skipped"
    CHORE_ASSIGNED = "chore:assigned"
    CHORE_OVERDUE = "chore:overdue"

    # Points events
    POINTS_UPDATED = "points:updated"
    LEADERBOARD_CHANGED = "leaderboard:changed"

    # Member events
    MEMBER_JOINED = "member:joined"
    MEMBER_LEFT = "member:left"
    MEMBER_ONLINE = "member:online"
    MEMBER_OFFLINE = "member:offline"

    # Household events
    HOUSEHOLD_UPDATED = "household:updated"
    INVITE_REGENERATED = "household:invite_regenerated"


class WSEvent(BaseModel):
    """WebSocket event message."""
    type: WSEventType
    payload: dict[str, Any]
    timestamp: datetime = None

    def __init__(self, **data):
        if 'timestamp' not in data or data['timestamp'] is None:
            data['timestamp'] = datetime.utcnow()
        super().__init__(**data)

    def to_json(self) -> dict:
        """Convert to JSON-serializable dict."""
        return {
            "type": self.type.value,
            "payload": self.payload,
            "timestamp": self.timestamp.isoformat()
        }


# Event factory functions
def chore_completed_event(
    assignment_id: UUID,
    chore_id: UUID,
    chore_name: str,
    completed_by_id: UUID,
    completed_by_name: str,
    completed_by_avatar: Optional[str],
    points_earned: int
) -> WSEvent:
    """Create a chore completed event."""
    return WSEvent(
        type=WSEventType.CHORE_COMPLETED,
        payload={
            "assignment_id": str(assignment_id),
            "chore_id": str(chore_id),
            "chore_name": chore_name,
            "completed_by": {
                "id": str(completed_by_id),
                "display_name": completed_by_name,
                "avatar_url": completed_by_avatar
            },
            "points_earned": points_earned
        }
    )


def chore_skipped_event(
    assignment_id: UUID,
    chore_id: UUID,
    chore_name: str,
    skipped_by_name: str,
    reason: Optional[str] = None
) -> WSEvent:
    """Create a chore skipped event."""
    return WSEvent(
        type=WSEventType.CHORE_SKIPPED,
        payload={
            "assignment_id": str(assignment_id),
            "chore_id": str(chore_id),
            "chore_name": chore_name,
            "skipped_by": skipped_by_name,
            "reason": reason
        }
    )


def points_updated_event(
    member_id: UUID,
    member_name: str,
    points_earned: int,
    new_total: int,
    new_weekly: int,
    trigger: str
) -> WSEvent:
    """Create a points updated event."""
    return WSEvent(
        type=WSEventType.POINTS_UPDATED,
        payload={
            "member_id": str(member_id),
            "member_name": member_name,
            "points_earned": points_earned,
            "new_total": new_total,
            "new_weekly": new_weekly,
            "trigger": trigger
        }
    )


def member_joined_event(
    member_id: UUID,
    user_id: UUID,
    display_name: str,
    avatar_url: Optional[str]
) -> WSEvent:
    """Create a member joined event."""
    return WSEvent(
        type=WSEventType.MEMBER_JOINED,
        payload={
            "member_id": str(member_id),
            "user_id": str(user_id),
            "display_name": display_name,
            "avatar_url": avatar_url
        }
    )
