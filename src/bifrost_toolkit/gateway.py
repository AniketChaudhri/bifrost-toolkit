import httpx

from bifrost_toolkit.settings import BIFROST_BASE_URL


def is_healthy() -> bool:
    try:
        return httpx.get(f"{BIFROST_BASE_URL}/health", timeout=3).status_code == 200
    except httpx.HTTPError:
        return False
