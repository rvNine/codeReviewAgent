from __future__ import annotations
import hashlib
from typing import Protocol, runtime_checkable
from ..config import get_settings

@runtime_checkable
class EmbeddingClient(Protocol):
    def embed(self, texts: list[str]) -> list[list[float]]: ...

class OpenAIEmbeddings_:
    def __init__(self, model: str, api_key: str):
        from langchain_openai import OpenAIEmbeddings
        self._emb = OpenAIEmbeddings(model=model, api_key=api_key)
    def embed(self, texts: list[str]) -> list[list[float]]:
        return self._emb.embed_documents(texts)

class FakeEmbeddings:
    def __init__(self, dim: int = 8):
        self.dim = dim
    def embed(self, texts: list[str]) -> list[list[float]]:
        out = []
        for t in texts:
            h = hashlib.sha256(t.encode()).digest()
            out.append([h[i % len(h)] / 255.0 for i in range(self.dim)])
        return out

def get_embeddings() -> EmbeddingClient:
    s = get_settings()
    if s.mock_llm or not s.openai_api_key:
        return FakeEmbeddings()
    return OpenAIEmbeddings_(s.openai_embedding_model, s.openai_api_key)
