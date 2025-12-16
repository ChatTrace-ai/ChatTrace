import os
from dataclasses import dataclass, field
from functools import lru_cache
from typing import Dict

DEFAULT_CHATLOG_BASE = "http://127.0.0.1:5030"


@dataclass
class Settings:
    chatlog_base_url: str
    llm_presets: Dict[str, Dict[str, str]] = field(default_factory=dict)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    chatlog_base = (os.getenv("WECHAT_CHATLOG_BASE_URL") or DEFAULT_CHATLOG_BASE).rstrip("/")
    llm_presets: Dict[str, Dict[str, str]] = {
        "kimi": {
            "model": "moonshot-v1-8k",
            "base_url": "https://api.moonshot.cn/v1/chat/completions",
            "api_key": os.getenv("KIMI_API_KEY", ""),
            "api_key_header": "Authorization",
            "api_key_prefix": "Bearer ",
        },
        "deepseek": {
            "model": "deepseek-chat",
            "base_url": "https://api.deepseek.com/chat/completions",
            "api_key": os.getenv("DEEPSEEK_API_KEY", ""),
            "api_key_header": "Authorization",
            "api_key_prefix": "Bearer ",
        },
    }
    return Settings(chatlog_base_url=chatlog_base, llm_presets=llm_presets)
