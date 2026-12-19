import httpx

from bifrost_toolkit.gateway import admin_auth, virtual_key_headers
from bifrost_toolkit.settings import BIFROST_BASE_URL, TOOLS_MODEL


def registered_servers() -> set[str]:
    response = httpx.get(f"{BIFROST_BASE_URL}/api/mcp/clients", auth=admin_auth(), timeout=5)
    response.raise_for_status()
    return {client["config"]["name"] for client in response.json().get("clients", [])}


def ask_with_tools(prompt: str, servers: list[str], model: str = TOOLS_MODEL) -> dict:
    response = httpx.post(
        f"{BIFROST_BASE_URL}/v1/chat/completions",
        headers=virtual_key_headers(),
        json={
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "bifrost": {"mcp": {"enabled": True, "code_mode": True, "servers": servers}},
        },
        timeout=120,
    )
    response.raise_for_status()
    return response.json()["choices"][0]["message"]
