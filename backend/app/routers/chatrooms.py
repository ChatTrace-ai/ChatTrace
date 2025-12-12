from typing import Optional

from fastapi import APIRouter, HTTPException, Query

from ..adapters import get_adapter, list_adapters
from ..adapters.base import AdapterError
from ..models import ChatApp, ChatRoom

router = APIRouter(prefix="/api", tags=["chatrooms"])


@router.get("/chatrooms", response_model=list[ChatRoom])
async def list_chatrooms(app: Optional[ChatApp] = Query(default=None, description="Filter by app")):
    """Return chatroom list across all apps or for a specific app."""
    if app:
        adapter = get_adapter(app)
        if adapter is None:
            raise HTTPException(status_code=400, detail=f"Unsupported app: {app}")

        try:
            return await adapter.list_chatrooms()
        except AdapterError as exc:
            raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc

    results: list[ChatRoom] = []
    for adapter in list_adapters():
        try:
            results.extend(await adapter.list_chatrooms())
        except AdapterError as exc:
            raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc

    return results
