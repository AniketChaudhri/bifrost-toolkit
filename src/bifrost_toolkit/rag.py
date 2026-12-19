from dataclasses import dataclass
from functools import cache

from langchain_qdrant import QdrantVectorStore
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams

from bifrost_toolkit import gateway
from bifrost_toolkit.embeddings import JinaEmbeddings
from bifrost_toolkit.settings import JINA_API_KEY, QDRANT_API_KEY, QDRANT_COLLECTION, QDRANT_PORT, QDRANT_URL

PROMPT = """Answer the question using only the context below. If the answer is not in the context, say so.

Context:
{context}

Question: {question}"""


@dataclass
class RagAnswer:
    answer: gateway.Answer
    sources: list[tuple[str, float]]


@cache
def qdrant() -> QdrantClient:
    return QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY, port=QDRANT_PORT)


@cache
def embeddings() -> JinaEmbeddings:
    return JinaEmbeddings(api_key=JINA_API_KEY)


def vector_store() -> QdrantVectorStore:
    return QdrantVectorStore(client=qdrant(), collection_name=QDRANT_COLLECTION, embedding=embeddings())


def index(texts: list[str]) -> None:
    client = qdrant()
    if client.collection_exists(QDRANT_COLLECTION):
        client.delete_collection(QDRANT_COLLECTION)

    dimensions = len(embeddings().embed_query("dimension probe"))
    client.create_collection(
        collection_name=QDRANT_COLLECTION,
        vectors_config=VectorParams(size=dimensions, distance=Distance.COSINE),
    )
    vector_store().add_texts(texts)


def ask(question: str, model: str, top_k: int = 3) -> RagAnswer:
    hits = vector_store().similarity_search_with_score(question, k=top_k)
    context = "\n".join(f"- {doc.page_content}" for doc, _score in hits)

    answer = gateway.ask(PROMPT.format(context=context, question=question), model)
    return RagAnswer(answer, [(doc.page_content, score) for doc, score in hits])
