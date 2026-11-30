from fastapi import APIRouter

from app.api.routers import auth_router

api_router = APIRouter()
api_router.include_router(auth_router)
