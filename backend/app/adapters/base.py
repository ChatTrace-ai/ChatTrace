from abc import ABC, abstractmethod

from ..models import ChatApp, ChatRoom
import httpx


class AdapterError(Exception):
    """Raised when an adapter fails to fetch or normalize data."""

    def __init__(self, message: str, status_code: int = 502):
        super().__init__(message)
        self.status_code = status_code


class ChatAdapter(ABC):
    """Common adapter interface for chat applications."""

    app: ChatApp

    @abstractmethod
    async def list_chatrooms(self) -> list[ChatRoom]:
        """Return normalized chatroom list for the app."""
        raise NotImplementedError

    @abstractmethod
    async def fetch_chatlog(self, params: dict) -> httpx.Response:
        """Fetch raw chatlog from underlying service."""
        raise NotImplementedError
