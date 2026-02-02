from fastapi import APIRouter

from . import auth, users, households, chores, assignments, points

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(users.router, prefix="/users", tags=["Users"])
api_router.include_router(households.router, prefix="/households", tags=["Households"])
api_router.include_router(chores.router, prefix="/chores", tags=["Chores"])
api_router.include_router(assignments.router, prefix="/assignments", tags=["Assignments"])
api_router.include_router(points.router, prefix="/points", tags=["Points"])
