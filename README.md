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

## Usage

Direct provider calls, without the gateway:

```
uv run bifrost-toolkit direct ask "What is the capital of France?" --provider mistral
uv run bifrost-toolkit direct stream "Write a Python email validator"
uv run bifrost-toolkit direct fallback "What is LangChain used for?"
```
