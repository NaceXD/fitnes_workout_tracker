from .auth import router as auth_router
from .exercises import router as exercises_router
from .users import router as users_router
from .workouts import router as workouts_router

__all__ = ["auth_router", "exercises_router", "users_router", "workouts_router"]
