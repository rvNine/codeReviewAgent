from __future__ import annotations
import math
from typing import Protocol, runtime_checkable
from ..config import get_settings
from ..schemas import RetrievedContext

@runtime_checkable
class VectorStore(Protocol):
    def upsert(self, namespace: str, items: list[dict]) -> None: ...
    def query(self, namespace: str, vector: list[float], top_k: int) -> list[RetrievedContext]: ...

def _cosine(a: list[float], b: list[float]) -> float:
    num = sum(x * y for x, y in zip(a, b))
    da = math.sqrt(sum(x * x for x in a)) or 1.0
    db = math.sqrt(sum(y * y for y in b)) or 1.0
    return num / (da * db)

class InMemoryVectorStore:
    """Fake store. items: {'id','vector','text','metadata','source_type'}."""
    def __init__(self):
        self._ns: dict[str, list[dict]] = {}
    def upsert(self, namespace: str, items: list[dict]) -> None:
        self._ns.setdefault(namespace, []).extend(items)
    def query(self, namespace: str, vector: list[float], top_k: int) -> list[RetrievedContext]:
        scored = sorted(
            ((_cosine(vector, it["vector"]), it) for it in self._ns.get(namespace, [])),
            key=lambda x: x[0], reverse=True)[:top_k]
        return [RetrievedContext(
            id=it["id"], namespace=namespace,
            source_type=it.get("source_type", "code"),
            file_path=it.get("metadata", {}).get("file_path"),
            text=it["text"], score=score, metadata=it.get("metadata", {}))
            for score, it in scored]

class PineconeStore:
    def __init__(self, index_name: str, api_key: str):
        from pinecone import Pinecone
        self._index = Pinecone(api_key=api_key).Index(index_name)
    def upsert(self, namespace: str, items: list[dict]) -> None:
        vectors = [{"id": it["id"], "values": it["vector"],
                    "metadata": {**it.get("metadata", {}), "text": it["text"],
                                 "source_type": it.get("source_type", "code")}}
                   for it in items]
        self._index.upsert(vectors=vectors, namespace=namespace)
    def query(self, namespace: str, vector: list[float], top_k: int) -> list[RetrievedContext]:
        res = self._index.query(namespace=namespace, vector=vector, top_k=top_k,
                                 include_metadata=True)
        out = []
        for m in res.get("matches", []):
            md = m.get("metadata", {})
            out.append(RetrievedContext(
                id=m["id"], namespace=namespace,
                source_type=md.get("source_type", "code"),
                file_path=md.get("file_path"), text=md.get("text", ""),
                score=m.get("score", 0.0), metadata=md))
        return out

def get_vector_store() -> tuple[VectorStore, bool]:
    s = get_settings()
    if s.mock_vector or not s.use_retrieval:
        return InMemoryVectorStore(), True   # degraded / fake
    try:
        return PineconeStore(s.pinecone_index_name, s.pinecone_api_key or ""), False
    except Exception:
        return InMemoryVectorStore(), True
