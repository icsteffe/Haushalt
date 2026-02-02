from contextlib import asynccontextmanager
from uuid import UUID

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession

from .config import get_settings
from .db.session import get_db
from .db.init_db import init_db
from .api.v1 import api_router
from .services.auth_service import AuthService
from .services.household_service import HouseholdService
from .websocket import manager, WSEvent, WSEventType

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    await init_db()
    yield
    # Shutdown
    pass


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Household Chores Management App API",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(api_router, prefix="/api/v1")


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "version": settings.app_version}


@app.websocket("/ws/{household_id}")
async def websocket_endpoint(
    websocket: WebSocket,
    household_id: UUID,
    token: str = Query(...),
):
    """WebSocket endpoint for real-time updates."""
    # Get database session
    async for db in get_db():
        try:
            # Verify token and get user
            auth_service = AuthService(db)
            user = await auth_service.get_current_user(token)

            # Verify household membership
            household_service = HouseholdService(db)
            member = await household_service.get_member(household_id, user.id)

            if not member or not member.is_active:
                await websocket.close(code=4003, reason="Not a member of this household")
                return

            # Connect to WebSocket
            await manager.connect(websocket, user.id, household_id)

            # Send connected event with online members
            online_members = manager.get_online_members(household_id)
            await websocket.send_json(
                WSEvent(
                    type=WSEventType.CONNECTED,
                    payload={
                        "household_id": str(household_id),
                        "online_members": online_members
                    }
                ).to_json()
            )

            try:
                while True:
                    # Keep connection alive and handle incoming messages
                    data = await websocket.receive_text()
                    # Currently we don't handle incoming messages from clients
                    # but this could be extended for typing indicators, etc.

            except WebSocketDisconnect:
                manager.disconnect(websocket, user.id, household_id)

                # Notify others
                await manager.broadcast_to_household(
                    household_id=household_id,
                    event=WSEvent(
                        type=WSEventType.MEMBER_OFFLINE,
                        payload={"user_id": str(user.id)}
                    ),
                    exclude_user_id=user.id
                )

        except Exception as e:
            await websocket.close(code=4001, reason=str(e))
            return


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
