"""Tajrobe's AI calls. They go through Core, which holds the provider keys, budgets and audit trail."""

import json
from typing import Any, Literal

from tajrobe_api.ai.pii import PIIMasker
from tajrobe_api.security.core_auth import in_a_tool
from tajrobe_api.services.core_client import CoreError, get_core_client

__all__ = ["AIUnavailable", "PIIMasker", "chat", "chat_json"]
_masker = PIIMasker()


class AIUnavailable(Exception):
    """Core has no model to offer right now. Callers show that, or carry on without AI."""


async def chat(
    route: Literal["fast", "smart"], system: str, user: str, *, json_mode: bool = False
) -> str:
    """One answer. Phone numbers, emails, cards and national codes are masked before they leave."""
    messages = _masker.mask_messages(
        [{"role": "system", "content": system}, {"role": "user", "content": user}]
    )
    timeout = 20 if in_a_tool() else (75 if json_mode else 20)
    body: dict[str, Any] = {"model": route, "messages": messages, "timeout_seconds": timeout}
    if json_mode:
        body["response_format"] = {"type": "json_object"}
        body["max_tokens"] = 2400
    try:
        answer = await get_core_client().call(
            "POST",
            "/ai/openai/v1/chat/completions",
            timeout=timeout + 2,
            json=body,
        )
        choice = answer["choices"][0]
        content = choice["message"]["content"]
        if (
            choice.get("finish_reason") not in ("stop", None)
            or not isinstance(content, str)
            or not content.strip()
        ):
            raise AIUnavailable
        return content.strip()
    except (CoreError, KeyError, IndexError, TypeError) as exc:
        raise AIUnavailable from exc


async def chat_json(route: Literal["fast", "smart"], system: str, user: str) -> dict[str, Any]:
    data = json.loads(await chat(route, system, user, json_mode=True))
    if not isinstance(data, dict):
        raise AIUnavailable
    return data
