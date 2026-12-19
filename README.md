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

Add Groq and Mistral under **Providers** in the web UI first. If virtual keys are enforced, create one
under **Virtual Keys** that allows both providers and set it as `BIFROST_VIRTUAL_KEY` in `.env`.

Through the gateway, picking the provider with a `provider/model` string:

```
uv run bifrost-toolkit ask "What is the capital of France?"
uv run bifrost-toolkit ask "Explain RAG in 3 bullets" --model mistral/mistral-large-latest
uv run bifrost-toolkit ask "What is LangChain used for?" --fallback
uv run bifrost-toolkit stream "Write a Python email validator" --model mistral/mistral-large-latest
```

Direct provider calls, without the gateway:

```
uv run bifrost-toolkit direct ask "What is the capital of France?" --provider mistral
uv run bifrost-toolkit direct stream "Write a Python email validator"
uv run bifrost-toolkit direct fallback "What is LangChain used for?"
```
