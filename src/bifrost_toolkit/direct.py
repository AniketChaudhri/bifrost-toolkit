import sys
import time
from collections.abc import Iterator
from dataclasses import dataclass
from functools import cache

import groq
from mistralai.client import Mistral

from bifrost_toolkit.settings import GROQ_API_KEY, GROQ_MODEL, MISTRAL_API_KEY, MISTRAL_MODEL

PROVIDERS = ("groq", "mistral")


@dataclass
class Result:
    text: str
    provider: str
    latency_ms: float
    total_tokens: int


@cache
def groq_client() -> groq.Groq:
    return groq.Groq(api_key=GROQ_API_KEY)


@cache
def mistral_client() -> Mistral:
    return Mistral(api_key=MISTRAL_API_KEY)


def user_message(prompt: str) -> list[dict]:
    return [{"role": "user", "content": prompt}]


def ask(prompt: str, provider: str) -> Result:
    start = time.perf_counter()
    if provider == "groq":
        response = groq_client().chat.completions.create(model=GROQ_MODEL, messages=user_message(prompt))
    else:
        response = mistral_client().chat.complete(model=MISTRAL_MODEL, messages=user_message(prompt))
    latency_ms = (time.perf_counter() - start) * 1000

    return Result(response.choices[0].message.content, provider, latency_ms, response.usage.total_tokens)


def stream(prompt: str) -> Iterator[str]:
    chunks = groq_client().chat.completions.create(model=GROQ_MODEL, messages=user_message(prompt), stream=True)
    for chunk in chunks:
        if chunk.choices and chunk.choices[0].delta.content:
            yield chunk.choices[0].delta.content


def ask_with_fallback(prompt: str) -> Result:
    try:
        return ask(prompt, "groq")
    except groq.APIError as error:
        print(f"Groq failed, retrying on Mistral: {error}", file=sys.stderr)
        return ask(prompt, "mistral")
