from enum import Enum
from typing import Optional

from pydantic import BaseModel


class ChatApp(str, Enum):
    """Supported chat applications."""

    wechat = "wechat"


class ChatRoom(BaseModel):
    """Normalized chatroom info returned by adapters."""

    id: str
    name: str
    member_count: Optional[int] = None
    app: ChatApp
    last_datetime: Optional[str] = None
    last_speaker: Optional[str] = None
    last_message: Optional[str] = None
