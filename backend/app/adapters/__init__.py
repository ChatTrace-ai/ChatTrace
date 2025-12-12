from typing import Optional

from ..models import ChatApp
from .base import ChatAdapter
from .wechat import WeChatAdapter

_adapters: dict[ChatApp, ChatAdapter] = {
    ChatApp.wechat: WeChatAdapter(),
}


def get_adapter(app: ChatApp) -> Optional[ChatAdapter]:
    return _adapters.get(app)


def list_adapters() -> list[ChatAdapter]:
    return list(_adapters.values())
