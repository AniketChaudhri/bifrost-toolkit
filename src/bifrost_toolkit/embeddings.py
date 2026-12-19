import httpx
from langchain_core.embeddings import Embeddings

JINA_URL = "https://api.jina.ai/v1/embeddings"


class JinaEmbeddings(Embeddings):
    def __init__(self, api_key: str, model: str = "jina-embeddings-v4"):
        self.api_key = api_key
        self.model = model

    def _embed(self, texts: list[str], task: str) -> list[list[float]]:
        response = httpx.post(
            JINA_URL,
            headers={"Authorization": f"Bearer {self.api_key}"},
            json={"model": self.model, "input": texts, "task": task},
            timeout=30,
        )
        response.raise_for_status()
        return [item["embedding"] for item in response.json()["data"]]

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return self._embed(texts, task="retrieval.passage")

    def embed_query(self, text: str) -> list[float]:
        return self._embed([text], task="retrieval.query")[0]
