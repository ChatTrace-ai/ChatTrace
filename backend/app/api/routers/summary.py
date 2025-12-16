from typing import Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from ...adapters.base import AdapterError
from ...functions.summary import summarize_chat
from ...llm import LLMError
from ...models import ChatApp


class SummaryRequest(BaseModel):
    app: ChatApp = Field(default=ChatApp.wechat)
    chatroom_id: str = Field(..., description="Chatroom id")
    chatroom_name: Optional[str] = Field(default=None, description="Chatroom display name")
    time: Optional[str] = Field(default=None, description="Time or range, YYYY-MM-DD or range")
    limit: int = Field(default=200, ge=1, le=1000, description="Max records to fetch")
    model: str = Field(..., description="LLM model name (e.g., kimi, deepseek)")
    api_key: Optional[str] = Field(default=None, description="API key for LLM (optional if preset env)")
    system_prompt: Optional[str] = Field(default=None, description="Custom system prompt")


class SummaryResponse(BaseModel):
    summary: str
    model: str
    chatroom_id: str
    chatroom_name: Optional[str]
    time: Optional[str]
    limit: int
    system_prompt: str


router = APIRouter(prefix="/api", tags=["summary"])


@router.post("/summary", response_model=SummaryResponse)
async def summary(req: SummaryRequest):
    try:
        result = await summarize_chat(
            app=req.app,
            chatroom_id=req.chatroom_id,
            chatroom_name=req.chatroom_name,
            time=req.time,
            limit=req.limit,
            model=req.model,
            api_key=req.api_key,
            system_prompt=req.system_prompt,
        )
        return result
    except AdapterError as exc:
        raise HTTPException(status_code=getattr(exc, "status_code", 502), detail=str(exc)) from exc
    except LLMError as exc:
        raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc
    except Exception as exc:
        # AdapterError already converted in summarize_chat
        if isinstance(exc, HTTPException):
            raise
        raise HTTPException(status_code=502, detail=str(exc)) from exc
