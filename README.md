# bifrost-toolkit

A command-line client for a self-hosted [Bifrost](https://github.com/maximhq/bifrost) AI gateway.

## Setup

```
cp .env.example .env    # add your API keys
uv sync
```

Start the gateway container and check it is reachable:

```
docker start bifrost
uv run bifrost-toolkit health
```

The Bifrost web UI runs at http://localhost:8080.
