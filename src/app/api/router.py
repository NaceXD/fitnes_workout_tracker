from fastapi import APIRouter

from app.api.routers import (
    auth_router,
    exercises_router,
    reports_router,
    users_router,
    workouts_router,
)

api_router = APIRouter()
api_router.include_router(auth_router)
api_router.include_router(users_router)
api_router.include_router(workouts_router)
api_router.include_router(exercises_router)
api_router.include_router(reports_router)
