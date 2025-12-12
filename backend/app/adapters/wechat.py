import csv
import json
import os
from typing import Any, Optional

import httpx

from ..models import ChatApp, ChatRoom
from .base import AdapterError, ChatAdapter

DEFAULT_CHATLOG_BASE = "http://127.0.0.1:5030"
CHATROOM_PATH = "/api/v1/chatroom"


class WeChatAdapter(ChatAdapter):
    """Adapter for WeChat chatlog service."""

    app = ChatApp.wechat

    def __init__(self, base_url: Optional[str] = None):
        env_base = os.getenv("WECHAT_CHATLOG_BASE_URL")
        resolved = (base_url or env_base or DEFAULT_CHATLOG_BASE).rstrip("/")
        self.base_url = resolved or DEFAULT_CHATLOG_BASE

    async def list_chatrooms(self) -> list[ChatRoom]:
        url = f"{self.base_url}{CHATROOM_PATH}"

        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(url)
                response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            message = f"WeChat chatlog responded with {exc.response.status_code}"
            raise AdapterError(message, status_code=502) from exc
        except httpx.RequestError as exc:
            raise AdapterError(f"Failed to reach WeChat chatlog service: {exc}") from exc

        items = _parse_chatrooms_response(response)
        chatrooms: list[ChatRoom] = []

        for record in items:
            normalized = self._normalize_record(record)
            if normalized:
                chatrooms.append(normalized)

        return chatrooms

    def _normalize_record(self, record: Any) -> Optional[ChatRoom]:
        if not isinstance(record, dict):
            return None

        chat_id = _derive_chat_id(record)
        if not chat_id:
            return None

        name = _derive_chat_name(record) or chat_id
        member_count = _derive_member_count(record)

        return ChatRoom(
            id=str(chat_id),
            name=str(name),
            member_count=member_count,
            app=self.app,
        )


def _parse_chatrooms_response(response: httpx.Response) -> list[Any]:
    """Parse chatroom list supporting JSON and CSV responses from chatlog."""
    content_type = (response.headers.get("content-type") or "").lower()

    # Prefer JSON when explicitly provided
    if "application/json" in content_type:
        try:
            payload = response.json()
        except ValueError as exc:
            raise AdapterError("Invalid JSON from WeChat chatlog service") from exc

        items = _extract_array(payload)
        if items:
            return items
        raise AdapterError("Unexpected JSON structure from WeChat chatlog service")

    text = response.text

    # Try parsing as JSON even if header is missing
    parsed_json = _maybe_parse_json(text)
    if parsed_json is not None:
        items = _extract_array(parsed_json)
        if items:
            return items

    csv_records = _parse_csv(text)
    if csv_records:
        return csv_records

    raise AdapterError("Unable to parse chatrooms response from WeChat chatlog service")


def _maybe_parse_json(text: str) -> Optional[Any]:
    if not text:
        return None

    try:
        return json.loads(text)
    except ValueError:
        return None


def _parse_csv(text: str) -> list[dict[str, str]]:
    if not text:
        return []

    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if len(lines) <= 1:
        return []

    reader = csv.DictReader(lines)
    records: list[dict[str, str]] = []
    for row in reader:
        # DictReader returns OrderedDict-like; coerce to plain dict with stripped values
        normalized = {k: (v.strip() if isinstance(v, str) else v) for k, v in row.items()}
        records.append(normalized)
    return records


def _extract_array(payload: Any) -> list[Any]:
    """Extract the first array from common chatlog response shapes."""
    if isinstance(payload, list):
        return payload

    if isinstance(payload, dict):
        data_value = payload.get("data")
        if isinstance(data_value, list):
            return data_value

        for value in payload.values():
            if isinstance(value, list):
                return value

    return []


def _derive_chat_id(record: dict[str, Any]) -> Optional[str]:
    candidates = [
        "talker",
        "wxid",
        "username",
        "userName",
        "id",
        "chatroom",
        "chatRoom",
        "Name",
    ]

    for key in candidates:
        value = record.get(key)
        if value:
            return str(value)

    return None


def _derive_chat_name(record: dict[str, Any]) -> Optional[str]:
    candidates = [
        "displayName",
        "remark",
        "nickname",
        "nickName",
        "name",
        "Remark",
        "NickName",
    ]

    for key in candidates:
        value = record.get(key)
        if value:
            return str(value)

    return None


def _derive_member_count(record: dict[str, Any]) -> Optional[int]:
    direct_keys = [
        "memberCount",
        "member_count",
        "member_num",
        "memberNum",
    ]

    for key in direct_keys:
        raw = record.get(key)
        if raw is None:
            continue

        try:
            count = int(raw)
        except (TypeError, ValueError):
            continue

        if count >= 0:
            return count

    for key in ["members", "memberList", "memberlist"]:
        members = record.get(key)
        if isinstance(members, list):
            return len(members)

    return None
