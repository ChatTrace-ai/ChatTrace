from typing import Literal, Optional

from fastapi import APIRouter, HTTPException, Query

from ...adapters import get_adapter, list_adapters
from ...adapters.base import AdapterError
from ...models import ChatApp, ChatRoom

router = APIRouter(prefix="/api", tags=["chatrooms"])


@router.get("/chatrooms", response_model=list[ChatRoom])
async def list_chatrooms(
    app: Optional[ChatApp] = Query(default=None, description="Filter by app"),
    sort_by: Optional[Literal["name", "member_count", "last_datetime"]] = Query(
        default=None, description="Sort chatrooms by name, member_count, or last_datetime"
    ),
    limit: int = Query(default=60, ge=1, description="Maximum number of chatrooms to return"),
):
    """Return chatroom list across all apps or for a specific app."""
    results: list[ChatRoom] = []

    if app:
        adapter = get_adapter(app)
        if adapter is None:
            raise HTTPException(status_code=400, detail=f"Unsupported app: {app}")

        try:
            results = await adapter.list_chatrooms()
        except AdapterError as exc:
            raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc

    else:
        for adapter in list_adapters():
            try:
                results.extend(await adapter.list_chatrooms())
            except AdapterError as exc:
                raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc

    if sort_by:
        results = _sort_chatrooms(results, sort_by)

    return results[:limit]


def _sort_chatrooms(chatrooms: list[ChatRoom], sort_by: Literal["name", "member_count", "last_datetime"]) -> list[ChatRoom]:
    if sort_by == "name":
        return sorted(chatrooms, key=lambda room: (room.name or "").lower())

    if sort_by == "member_count":
        return sorted(
            chatrooms,
            key=lambda room: (room.member_count if room.member_count is not None else -1),
            reverse=True,
        )

    if sort_by == "last_datetime":
        return sorted(
            chatrooms,
            key=lambda room: room.last_datetime or "",
            reverse=True,
        )

    return chatrooms
