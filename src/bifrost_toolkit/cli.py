import argparse

from bifrost_toolkit import gateway
from bifrost_toolkit.settings import BIFROST_BASE_URL


def health(args: argparse.Namespace) -> None:
    if not gateway.is_healthy():
        raise SystemExit(f"Bifrost is not reachable at {BIFROST_BASE_URL}. Start it with: docker start bifrost")
    print(f"Bifrost is up at {BIFROST_BASE_URL}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="bifrost-toolkit")
    commands = parser.add_subparsers(required=True)

    commands.add_parser("health", help="check that the gateway is running").set_defaults(run=health)

    return parser


def main() -> None:
    args = build_parser().parse_args()
    args.run(args)
