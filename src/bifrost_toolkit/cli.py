import argparse
import pprint
from collections import Counter

import httpx
import openai

from bifrost_toolkit import direct, gateway, tools
from bifrost_toolkit.settings import BIFROST_BASE_URL, DEFAULT_FALLBACK, DEFAULT_MODEL


def print_result(result: direct.Result) -> None:
    print(result.text)
    print(f"\n[{result.provider}] {result.latency_ms:.0f} ms, {result.total_tokens} tokens")


def print_stream(chunks) -> None:
    for text in chunks:
        print(text, end="", flush=True)
    print()


def health(args: argparse.Namespace) -> None:
    if not gateway.is_healthy():
        raise SystemExit(f"Bifrost is not reachable at {BIFROST_BASE_URL}. Start it with: docker start bifrost")
    print(f"Bifrost is up at {BIFROST_BASE_URL}")


def direct_ask(args: argparse.Namespace) -> None:
    print_result(direct.ask(args.prompt, args.provider))


def direct_stream(args: argparse.Namespace) -> None:
    print_stream(direct.stream(args.prompt))


def direct_fallback(args: argparse.Namespace) -> None:
    print_result(direct.ask_with_fallback(args.prompt))


def gateway_ask(args: argparse.Namespace) -> None:
    answer = gateway.ask(args.prompt, args.model, args.fallback, args.virtual_key)
    print(f"[{answer.provider}] {answer.text}")


def gateway_stream(args: argparse.Namespace) -> None:
    print_stream(gateway.stream(args.prompt, args.model))


def balance(args: argparse.Namespace) -> None:
    counts = Counter(gateway.key_used(args.model) for _ in range(args.requests))
    print(f"Requests per key ({args.requests} calls):", dict(counts))


def logs(args: argparse.Namespace) -> None:
    pprint.pprint(gateway.recent_logs(args.limit))


def tools_list(args: argparse.Namespace) -> None:
    print("Registered MCP servers:", ", ".join(sorted(tools.registered_servers())) or "none")


def tools_ask(args: argparse.Namespace) -> None:
    missing = set(args.server) - tools.registered_servers()
    if missing:
        raise SystemExit(f"Not registered in Bifrost: {', '.join(sorted(missing))}")
    message = tools.ask_with_tools(args.prompt, args.server)
    print(message.get("content") or message.get("tool_calls"))


def add_gateway_commands(commands) -> None:
    ask = commands.add_parser("ask", help="one completion through the gateway")
    ask.add_argument("prompt")
    ask.add_argument("--model", default=DEFAULT_MODEL, help="provider/model, e.g. mistral/mistral-large-latest")
    ask.add_argument("--fallback", nargs="?", const=DEFAULT_FALLBACK, help=f"fallback model (default: {DEFAULT_FALLBACK})")
    ask.add_argument("--virtual-key", help="use this virtual key instead of BIFROST_VIRTUAL_KEY")
    ask.set_defaults(run=gateway_ask)

    stream = commands.add_parser("stream", help="stream a completion through the gateway")
    stream.add_argument("prompt")
    stream.add_argument("--model", default=DEFAULT_MODEL)
    stream.set_defaults(run=gateway_stream)

    balance_parser = commands.add_parser("balance", help="show how requests spread across provider keys")
    balance_parser.add_argument("--model", default=DEFAULT_MODEL)
    balance_parser.add_argument("--requests", type=int, default=10)
    balance_parser.set_defaults(run=balance)

    logs_parser = commands.add_parser("logs", help="show recent requests logged by the gateway")
    logs_parser.add_argument("--limit", type=int, default=5)
    logs_parser.set_defaults(run=logs)


def add_tools_commands(commands) -> None:
    tools_commands = commands.add_parser("tools", help="MCP tools through the gateway").add_subparsers(required=True)

    tools_commands.add_parser("list", help="list registered MCP servers").set_defaults(run=tools_list)

    ask = tools_commands.add_parser("ask", help="answer a prompt using MCP tools")
    ask.add_argument("prompt")
    ask.add_argument("--server", action="append", required=True, help="MCP server name, repeatable")
    ask.set_defaults(run=tools_ask)


def add_direct_commands(commands) -> None:
    direct_commands = commands.add_parser("direct", help="call providers with their own SDKs").add_subparsers(
        required=True
    )

    ask = direct_commands.add_parser("ask", help="one completion from a single provider")
    ask.add_argument("prompt")
    ask.add_argument("--provider", choices=direct.PROVIDERS, default="groq")
    ask.set_defaults(run=direct_ask)

    stream = direct_commands.add_parser("stream", help="stream a completion from Groq")
    stream.add_argument("prompt")
    stream.set_defaults(run=direct_stream)

    fallback = direct_commands.add_parser("fallback", help="try Groq, fall back to Mistral by hand")
    fallback.add_argument("prompt")
    fallback.set_defaults(run=direct_fallback)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="bifrost-toolkit")
    commands = parser.add_subparsers(required=True)

    commands.add_parser("health", help="check that the gateway is running").set_defaults(run=health)
    add_gateway_commands(commands)
    add_tools_commands(commands)
    add_direct_commands(commands)

    return parser


def main() -> None:
    args = build_parser().parse_args()
    try:
        args.run(args)
    except (openai.APIError, httpx.HTTPError) as error:
        raise SystemExit(f"Gateway request failed: {error}")
