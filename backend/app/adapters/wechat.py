import csv
import os
import re
from typing import Any, Dict, List, Optional

import httpx

from ..models import ChatApp, ChatRoom
from .base import AdapterError, ChatAdapter

DEFAULT_CHATLOG_BASE = "http://127.0.0.1:5030"
CHATROOM_PATH = "/api/v1/chatroom"
SESSION_PATH = "/api/v1/session"
CHATLOG_PATH = "/api/v1/chatlog"
CSV_FIELDS = ["Name", "Remark", "NickName", "Owner", "UserCount"]


class WeChatAdapter(ChatAdapter):
    """Adapter for WeChat chatlog service (fixed CSV schema)."""

    app = ChatApp.wechat

    def __init__(self, base_url: Optional[str] = None):
        env_base = os.getenv("WECHAT_CHATLOG_BASE_URL")
        resolved = (base_url or env_base or DEFAULT_CHATLOG_BASE).rstrip("/")
        self.base_url = resolved or DEFAULT_CHATLOG_BASE

    async def list_chatrooms(self) -> List[ChatRoom]:
        chatroom_url = f"{self.base_url}{CHATROOM_PATH}"
        session_url = f"{self.base_url}{SESSION_PATH}"

        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                chatroom_resp, session_resp = await client.get(chatroom_url), await client.get(
                    session_url
                )
                chatroom_resp.raise_for_status()
                session_resp.raise_for_status()
        except httpx.HTTPStatusError as exc:
            message = f"WeChat chatlog responded with {exc.response.status_code}"
            raise AdapterError(message, status_code=502) from exc
        except httpx.RequestError as exc:
            raise AdapterError(f"Failed to reach WeChat chatlog service: {exc}") from exc

        records = _parse_csv_response(chatroom_resp.text)
        session_map = _parse_sessions(session_resp.text)

        chatrooms: List[ChatRoom] = []
        for record in records:
            normalized = _normalize_record(record, session_map)
            if normalized:
                chatrooms.append(normalized)

        return chatrooms

    async def fetch_chatlog(self, params: Dict[str, Any]) -> httpx.Response:
        """Fetch raw chatlog from chatlog service."""
        url = f"{self.base_url}{CHATLOG_PATH}"
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(url, params=params)
                response.raise_for_status()
                return response
        except httpx.HTTPStatusError as exc:
            message = f"WeChat chatlog responded with {exc.response.status_code}"
            raise AdapterError(message, status_code=502) from exc
        except httpx.RequestError as exc:
            raise AdapterError(f"Failed to reach WeChat chatlog service: {exc}") from exc


def _parse_csv_response(text: str) -> List[Dict[str, str]]:
    if not text or not text.strip():
        raise AdapterError("Empty CSV from WeChat chatlog service")

    lines = [line for line in text.splitlines() if line.strip()]
    reader = csv.DictReader(lines)

    if reader.fieldnames is None or any(field not in reader.fieldnames for field in CSV_FIELDS):
        raise AdapterError("Unexpected CSV header from WeChat chatlog service")

    records: List[Dict[str, str]] = []
    for row in reader:
        cleaned = {key: (value or "").strip() for key, value in row.items()}
        if cleaned.get("Name"):
            records.append(cleaned)

    return records


def _normalize_record(record: Dict[str, Any], session_map: Dict[str, Dict[str, str]]) -> Optional[ChatRoom]:
    chat_id = record.get("Name")
    if not chat_id:
        return None

    name = record.get("Remark") or record.get("NickName") or chat_id
    member_count = _parse_int(record.get("UserCount"))
    session = session_map.get(chat_id, {})
    last_dt = None
    if session.get("date") and session.get("time"):
        last_dt = f"{session['date']} {session['time']}"

    return ChatRoom(
        id=str(chat_id),
        name=str(name),
        member_count=member_count,
        app=ChatApp.wechat,
        last_datetime=last_dt,
        last_speaker=session.get("speaker"),
        last_message=session.get("message"),
    )


def _parse_int(value: Any) -> Optional[int]:
    if value is None:
        return None
    try:
        result = int(value)
        return result if result >= 0 else None
    except (TypeError, ValueError):
        return None


SESSION_HEADER_RE = re.compile(
    r"^(?P<speaker>.+?)\((?P<talker>[^)]+)\)\s+(?P<date>\d{4}-\d{2}-\d{2})\s+(?P<time>\d{2}:\d{2}:\d{2})$"
)


def _parse_sessions(text: str) -> Dict[str, Dict[str, str]]:
    """Parse session text; only keep chatrooms (talker contains '@chatroom')."""
    if not text:
        return {}

    blocks = [block.strip() for block in re.split(r"\n{2,}", text) if block.strip()]
    sessions: Dict[str, Dict[str, str]] = {}

    for block in blocks:
        lines = [line.strip() for line in block.splitlines() if line.strip()]
        if not lines:
            continue

        header = lines[0]
        match = SESSION_HEADER_RE.match(header)
        if not match:
            continue

        talker = match.group("talker")
        if "@chatroom" not in talker:
            continue

        speaker = match.group("speaker").strip()
        date = match.group("date")
        time = match.group("time")
        message = "\n".join(lines[1:]).strip()

        sessions[talker] = {
            "speaker": speaker,
            "date": date,
            "time": time,
            "message": message,
        }

    return sessions
