"""Optional OpenAI chat (set OPENAI_API_KEY in .env)."""

from __future__ import annotations

import json
import os
from typing import Any

import aiohttp


async def chat_complete(
    messages: list[dict[str, str]],
    *,
    model: str | None = None,
    max_tokens: int = 800,
) -> str | None:
    key = os.getenv("OPENAI_API_KEY", "").strip()
    if not key:
        return None
    model = model or os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    url = "https://api.openai.com/v1/chat/completions"
    payload: dict[str, Any] = {
        "model": model,
        "messages": messages,
        "max_tokens": max_tokens,
        "temperature": 0.7,
    }
    headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(url, headers=headers, data=json.dumps(payload), timeout=60) as resp:
                if resp.status != 200:
                    return None
                data = await resp.json()
                return data["choices"][0]["message"]["content"].strip()
    except Exception:
        return None


async def moderate_text(text: str) -> dict[str, Any] | None:
    """OpenAI moderation endpoint; returns scores or None."""
    key = os.getenv("OPENAI_API_KEY", "").strip()
    if not key:
        return None
    url = "https://api.openai.com/v1/moderations"
    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(
                url,
                headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
                data=json.dumps({"input": text[:8000]}),
                timeout=30,
            ) as resp:
                if resp.status != 200:
                    return None
                return await resp.json()
    except Exception:
        return None
