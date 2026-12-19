import json
from collections.abc import Iterator
from dataclasses import dataclass
from functools import cache

import httpx
from openai import OpenAI

from bifrost_toolkit.settings import (
    BIFROST_ADMIN_PASSWORD,
    BIFROST_ADMIN_USERNAME,
    BIFROST_BASE_URL,
    BIFROST_VIRTUAL_KEY,
)

FALLBACK_HEADER = "x-bifrost-fallback-models"
VIRTUAL_KEY_HEADER = "x-bf-vk"


@dataclass
class Answer:
    text: str
    provider: str


def virtual_key_headers(virtual_key: str = BIFROST_VIRTUAL_KEY) -> dict[str, str]:
    return {VIRTUAL_KEY_HEADER: virtual_key} if virtual_key else {}


def admin_auth() -> tuple[str, str] | None:
    return (BIFROST_ADMIN_USERNAME, BIFROST_ADMIN_PASSWORD) if BIFROST_ADMIN_USERNAME else None


@cache
def client(virtual_key: str = BIFROST_VIRTUAL_KEY) -> OpenAI:
    return OpenAI(
        api_key="unused",
        base_url=f"{BIFROST_BASE_URL}/v1",
        default_headers=virtual_key_headers(virtual_key),
    )


def is_healthy() -> bool:
    try:
        return httpx.get(f"{BIFROST_BASE_URL}/health", timeout=3).status_code == 200
    except httpx.HTTPError:
        return False


def ask(prompt: str, model: str, fallback: str | None = None, virtual_key: str | None = None) -> Answer:
    headers = {FALLBACK_HEADER: fallback} if fallback else None
    raw = client(virtual_key or BIFROST_VIRTUAL_KEY).chat.completions.with_raw_response.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        extra_headers=headers,
    )
    completion = raw.parse()
    provider = json.loads(raw.text).get("extra_fields", {}).get("provider", "unknown")
    return Answer(completion.choices[0].message.content, provider)


def stream(prompt: str, model: str) -> Iterator[str]:
    chunks = client().chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        stream=True,
    )
    for chunk in chunks:
        if chunk.choices and chunk.choices[0].delta.content:
            yield chunk.choices[0].delta.content


def key_used(model: str, prompt: str = "Hello") -> str:
    response = httpx.post(
        f"{BIFROST_BASE_URL}/v1/chat/completions",
        headers=virtual_key_headers(),
        json={"model": model, "messages": [{"role": "user", "content": prompt}]},
        timeout=30,
    )
    response.raise_for_status()
    return response.json().get("extra_fields", {}).get("routing_info", {}).get("key", "unknown")


def recent_logs(limit: int) -> dict:
    response = httpx.get(f"{BIFROST_BASE_URL}/api/logs", params={"limit": limit}, auth=admin_auth(), timeout=5)
    response.raise_for_status()
    return response.json()
