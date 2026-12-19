import json
from collections.abc import Iterator
from dataclasses import dataclass
from functools import cache

import httpx
from openai import OpenAI

from bifrost_toolkit.settings import BIFROST_BASE_URL, BIFROST_VIRTUAL_KEY

FALLBACK_HEADER = "x-bifrost-fallback-models"
VIRTUAL_KEY_HEADER = "x-bf-vk"


@dataclass
class Answer:
    text: str
    provider: str


def auth_headers() -> dict[str, str]:
    return {VIRTUAL_KEY_HEADER: BIFROST_VIRTUAL_KEY} if BIFROST_VIRTUAL_KEY else {}


@cache
def client() -> OpenAI:
    return OpenAI(api_key="unused", base_url=f"{BIFROST_BASE_URL}/v1", default_headers=auth_headers())


def is_healthy() -> bool:
    try:
        return httpx.get(f"{BIFROST_BASE_URL}/health", timeout=3).status_code == 200
    except httpx.HTTPError:
        return False


def ask(prompt: str, model: str, fallback: str | None = None) -> Answer:
    headers = {FALLBACK_HEADER: fallback} if fallback else None
    raw = client().chat.completions.with_raw_response.create(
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
