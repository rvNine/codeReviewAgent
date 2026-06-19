from __future__ import annotations
import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

def _flag(name: str) -> bool:
    return os.getenv(name, "0").strip().lower() in {"1", "true", "yes"}

@dataclass(frozen=True)
class Settings:
    openai_api_key: str | None
    nebius_api_key: str | None
    pinecone_api_key: str | None
    pinecone_index_name: str
    openai_chat_model: str
    openai_embedding_model: str
    output_dir: Path
    mock_llm: bool
    mock_vector: bool
    use_retrieval: bool
    llm_seed: int

@lru_cache
def get_settings() -> Settings:
    openai_key = os.getenv("OPENAI_API_KEY") or None
    pinecone_key = os.getenv("PINECONE_API_KEY") or None
    return Settings(
        openai_api_key=openai_key,
        nebius_api_key=os.getenv("NEBIUS_API_KEY") or None,
        pinecone_api_key=pinecone_key,
        pinecone_index_name=os.getenv("PINECONE_INDEX_NAME", "code-review-agent"),
        openai_chat_model=os.getenv("OPENAI_CHAT_MODEL", "gpt-4o-mini"),
        openai_embedding_model=os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small"),
        output_dir=Path(os.getenv("OUTPUT_DIR", "reports")),
        # Fakes engage when explicitly forced OR when the key is absent.
        mock_llm=_flag("MOCK_LLM") or not openai_key,
        mock_vector=_flag("MOCK_VECTOR") or not pinecone_key,
        use_retrieval=os.getenv("USE_RETRIEVAL", "1").strip().lower() in {"1", "true", "yes"},
        # Best-effort determinism: temperature=0 alone is not reproducible for these
        # models; a fixed seed makes repeated runs much more stable.
        llm_seed=int(os.getenv("LLM_SEED", "7")),
    )
