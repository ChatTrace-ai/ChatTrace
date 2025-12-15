from typing import Any, Dict, Optional

from fastapi import APIRouter, HTTPException, Query, Response
from fastapi.responses import JSONResponse

from ...adapters import get_adapter
from ...adapters.base import AdapterError
from ...models import ChatApp

router = APIRouter(prefix="/api", tags=["chatlog"])


@router.get("/chatlog")
async def fetch_chatlog(
    talker: Optional[str] = Query(default=None, description="Talker/chatroom identifier"),
    time: Optional[str] = Query(default=None, description="Time range, YYYY-MM-DD or range"),
    limit: Optional[int] = Query(default=None, ge=1),
    offset: Optional[int] = Query(default=None, ge=0),
    format: Optional[str] = Query(default=None, description="Upstream format (json/csv/text)"),
    app: ChatApp = Query(default=ChatApp.wechat, description="Chat app to query"),
):
    adapter = get_adapter(app)
    if adapter is None:
        raise HTTPException(status_code=400, detail=f"Unsupported app: {app}")

    params: Dict[str, Any] = {}
    if talker:
        params["talker"] = talker
    if time:
        params["time"] = time
    if limit is not None:
        params["limit"] = limit
    if offset is not None:
        params["offset"] = offset
    if format:
        params["format"] = format

    try:
        upstream_response = await adapter.fetch_chatlog(params)
    except AdapterError as exc:
        raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc

    content_type = (upstream_response.headers.get("content-type") or "").split(";")[0].lower()

    if "application/json" in content_type:
        try:
            payload = upstream_response.json()
        except ValueError:
            payload = {"raw": upstream_response.text}
        return JSONResponse(content=payload, status_code=upstream_response.status_code)

    return Response(
        content=upstream_response.content,
        status_code=upstream_response.status_code,
        media_type=content_type or "text/plain",
    )
