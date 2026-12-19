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

Gateway features. `logs` and `tools` use the management API, which needs `BIFROST_ADMIN_USERNAME`
and `BIFROST_ADMIN_PASSWORD` when dashboard login is on:

```
uv run bifrost-toolkit balance --requests 10
uv run bifrost-toolkit logs --limit 5
uv run bifrost-toolkit ask "Hi" --virtual-key sk-bf-...
uv run bifrost-toolkit tools list
uv run bifrost-toolkit tools ask "What are the stream modes in langgraph?" --server deepwiki
```

MCP servers are added under **MCP Gateway** in the web UI, with **Auto-execute** on for their tools.

RAG over `data/knowledge.txt`, with Jina embeddings, Qdrant Cloud retrieval and generation through the
gateway. Set `QDRANT_PORT=443` if port 6333 is blocked on your network:

```
uv run bifrost-toolkit rag index
uv run bifrost-toolkit rag ask "What hardware does Groq use for inference?"
```

Direct provider calls, without the gateway:

```
uv run bifrost-toolkit direct ask "What is the capital of France?" --provider mistral
uv run bifrost-toolkit direct stream "Write a Python email validator"
uv run bifrost-toolkit direct fallback "What is LangChain used for?"
```

## Layout

```
src/bifrost_toolkit/
├── settings.py     environment and model names
├── direct.py       Groq and Mistral SDKs, no gateway
├── gateway.py      chat, streaming, load balancing and logs through Bifrost
├── tools.py        MCP tool calls through Bifrost
├── embeddings.py   Jina embeddings for LangChain
├── rag.py          Qdrant indexing and retrieval-augmented answers
└── cli.py          command-line entry point
data/knowledge.txt  documents for the RAG demo
```
