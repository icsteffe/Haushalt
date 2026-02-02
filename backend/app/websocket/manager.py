import json
from typing import Optional
from uuid import UUID

from fastapi import WebSocket

from .events import WSEvent, WSEventType


class ConnectionManager:
    """Manages WebSocket connections for real-time updates."""

    def __init__(self):
        # Maps household_id -> set of (user_id, websocket)
        self.household_connections: dict[str, set[tuple[str, WebSocket]]] = {}
        # Maps user_id -> set of websockets (user can have multiple tabs)
        self.user_connections: dict[str, set[WebSocket]] = {}

    async def connect(
        self,
        websocket: WebSocket,
        user_id: UUID,
        household_id: UUID
    ) -> None:
        """Connect a user to a household channel."""
        await websocket.accept()

        hid = str(household_id)
        uid = str(user_id)

        # Add to household connections
        if hid not in self.household_connections:
            self.household_connections[hid] = set()
        self.household_connections[hid].add((uid, websocket))

        # Add to user connections
        if uid not in self.user_connections:
            self.user_connections[uid] = set()
        self.user_connections[uid].add(websocket)

        # Notify others in household
        await self.broadcast_to_household(
            household_id=household_id,
            event=WSEvent(
                type=WSEventType.MEMBER_ONLINE,
                payload={"user_id": uid}
            ),
            exclude_user_id=user_id
        )

    def disconnect(self, websocket: WebSocket, user_id: UUID, household_id: UUID) -> None:
        """Disconnect a user from a household channel."""
        hid = str(household_id)
        uid = str(user_id)

        # Remove from household connections
        if hid in self.household_connections:
            self.household_connections[hid].discard((uid, websocket))
            if not self.household_connections[hid]:
                del self.household_connections[hid]

        # Remove from user connections
        if uid in self.user_connections:
            self.user_connections[uid].discard(websocket)
            if not self.user_connections[uid]:
                del self.user_connections[uid]

    async def broadcast_to_household(
        self,
        household_id: UUID,
        event: WSEvent,
        exclude_user_id: Optional[UUID] = None
    ) -> None:
        """Broadcast an event to all users in a household."""
        hid = str(household_id)
        exclude_uid = str(exclude_user_id) if exclude_user_id else None

        if hid not in self.household_connections:
            return

        message = json.dumps(event.to_json())
        disconnected = []

        for uid, websocket in self.household_connections[hid]:
            if exclude_uid and uid == exclude_uid:
                continue

            try:
                await websocket.send_text(message)
            except Exception:
                disconnected.append((uid, websocket))

        # Clean up disconnected
        for conn in disconnected:
            self.household_connections[hid].discard(conn)

    async def send_to_user(
        self,
        user_id: UUID,
        event: WSEvent
    ) -> None:
        """Send an event to a specific user (all their connections)."""
        uid = str(user_id)

        if uid not in self.user_connections:
            return

        message = json.dumps(event.to_json())
        disconnected = []

        for websocket in self.user_connections[uid]:
            try:
                await websocket.send_text(message)
            except Exception:
                disconnected.append(websocket)

        # Clean up disconnected
        for ws in disconnected:
            self.user_connections[uid].discard(ws)

    def get_online_members(self, household_id: UUID) -> list[str]:
        """Get list of online user IDs in a household."""
        hid = str(household_id)

        if hid not in self.household_connections:
            return []

        return list(set(uid for uid, _ in self.household_connections[hid]))

    def is_user_online(self, user_id: UUID) -> bool:
        """Check if a user is currently online."""
        return str(user_id) in self.user_connections


# Global connection manager instance
manager = ConnectionManager()
