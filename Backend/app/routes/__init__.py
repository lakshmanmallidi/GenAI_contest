# Routes package
from app.routes.auth import router as auth_router
from app.routes.tasks import router as tasks_router
from app.routes.leaderboard import router as leaderboard_router
from app.routes.admin import router as admin_router

__all__ = ["auth_router", "tasks_router", "leaderboard_router", "admin_router"]
