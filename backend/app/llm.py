from dataclasses import dataclass
from typing import Any, Dict, Optional

import httpx
from .config import get_settings


@dataclass
class LLMConfig:
    name: str
    model: str
    base_url: str
    api_key: Optional[str] = None
    api_key_header: str = "Authorization"
    api_key_prefix: str = "Bearer "


class LLMError(Exception):
    def __init__(self, message: str, status_code: int = 502):
        super().__init__(message)
        self.status_code = status_code


class LLMManager:
    """Simple LLM client with preset providers."""

    def __init__(self, presets: Optional[Dict[str, LLMConfig]] = None):
        if presets is not None:
            self.presets = presets
        else:
            settings = get_settings()
            self.presets = {
                name: LLMConfig(
                    name=name,
                    model=cfg.get("model", name),
                    base_url=cfg.get("base_url", ""),
                    api_key=cfg.get("api_key") or None,
                    api_key_header=cfg.get("api_key_header", "Authorization"),
                    api_key_prefix=cfg.get("api_key_prefix", "Bearer "),
                )
                for name, cfg in settings.llm_presets.items()
            }

    def resolve_config(self, model: str) -> LLMConfig:
        cfg = self.presets.get(model)
        if cfg:
            return cfg
        return LLMConfig(name=model, model=model, base_url="")

    async def send(
        self,
        model: str,
        messages: list[dict[str, Any]],
        api_key: Optional[str] = None,
        system_prompt: Optional[str] = None,
    ) -> str:
        cfg = self.resolve_config(model)
        resolved_api_key = api_key or cfg.api_key
        if not cfg.base_url:
            raise LLMError(f"Unknown model: {model}", status_code=400)
        if not resolved_api_key:
            raise LLMError(f"API key required for model {model}", status_code=400)

        payload = {
            "model": cfg.model,
            "messages": (
                [{"role": "system", "content": system_prompt}]
                if system_prompt
                else []
            )
            + messages,
            "temperature": 0.3,
        }

        headers = {cfg.api_key_header: f"{cfg.api_key_prefix}{resolved_api_key}"}

        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                resp = await client.post(cfg.base_url, json=payload, headers=headers)
                resp.raise_for_status()
                data = resp.json()
        except httpx.HTTPStatusError as exc:
            raise LLMError(
                f"LLM responded with status {exc.response.status_code}, error: {exc.response.json()}", status_code=502
            ) from exc
        except httpx.RequestError as exc:
            raise LLMError(f"Failed to reach LLM service: {exc}", status_code=502) from exc
        except ValueError as exc:
            raise LLMError("Invalid JSON from LLM service", status_code=502) from exc

        content = self._extract_content(data)
        if content is None:
            raise LLMError("No content returned from LLM", status_code=502)
        return content

    @staticmethod
    def _extract_content(data: Dict[str, Any]) -> Optional[str]:
        choices = data.get("choices")
        if not choices:
            return None
        first = choices[0]
        if not isinstance(first, dict):
            return None
        message = first.get("message")
        if not isinstance(message, dict):
            return None
        return message.get("content")
