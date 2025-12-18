from typing import Any, Dict, Optional

from ..adapters import get_adapter
from ..adapters.base import AdapterError
from ..llm import LLMError, LLMManager
from ..models import ChatApp

DEFAULT_SYSTEM_PROMPT = (
    "You are a concise assistant that summarizes group chats. "
    "Produce a brief summary highlighting decisions, action items, and key points. "
    "Respond in Chinese. Use markdown format for clarity."
)


async def summarize_chat(
    app: ChatApp,
    chatroom_id: str,
    chatroom_name: Optional[str],
    time: Optional[str],
    limit: int,
    model: str,
    api_key: Optional[str],
    system_prompt: Optional[str],
    llm_manager: Optional[LLMManager] = None,
) -> Dict[str, Any]:
    adapter = get_adapter(app)
    if adapter is None:
        raise AdapterError(f"Unsupported app: {app}", status_code=400)

    params: Dict[str, Any] = {"talker": chatroom_id, "limit": limit}
    if time:
        params["time"] = time

    chatlog_resp = await adapter.fetch_chatlog(params)
    content_type = (chatlog_resp.headers.get("content-type") or "").lower()

    context = ""
    if "application/json" in content_type:
        try:
            data = chatlog_resp.json()
            context = _format_json_chatlog(data)
        except ValueError:
            context = chatlog_resp.text
    else:
        context = chatlog_resp.text

    display_name = chatroom_name or chatroom_id
    messages = [{"role": "user", "content": f"群聊 {display_name} 的近期聊天记录：\n{context}"}]
    prompt = system_prompt or DEFAULT_SYSTEM_PROMPT

    manager = llm_manager or LLMManager()
    summary = await manager.send(model=model, messages=messages, api_key=api_key, system_prompt=prompt)

    return {
        "summary": summary,
        "model": model,
        "chatroom_id": chatroom_id,
        "chatroom_name": chatroom_name,
        "time": time,
        "limit": limit,
        "system_prompt": prompt,
    }


def _format_json_chatlog(data: Any) -> str:
    if not isinstance(data, dict):
        return str(data)

    items = data.get("data") or data.get("messages") or data.get("logs") or []
    if not isinstance(items, list):
        return str(data)

    lines: list[str] = []
    for item in items:
        if not isinstance(item, dict):
            continue
        sender = item.get("senderName") or item.get("sender") or item.get("talker") or ""
        content = item.get("content") or item.get("text") or item.get("message") or ""
        time = item.get("time") or item.get("timestamp") or ""
        line = f"[{time}] {sender}: {content}"
        lines.append(line)

    return "\n".join(lines) if lines else str(data)
