from fastapi import APIRouter

from .routers import chatrooms_router, chatlog_router, summary_router

api_router = APIRouter()

api_router.include_router(chatrooms_router)
api_router.include_router(chatlog_router)
api_router.include_router(summary_router)

__all__ = ["api_router"]
