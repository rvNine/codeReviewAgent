from __future__ import annotations
from typing import Protocol, runtime_checkable
from pydantic import BaseModel
from ..config import get_settings

@runtime_checkable
class LLMClient(Protocol):
    def complete_json(self, system: str, user: str, schema: type[BaseModel]) -> BaseModel: ...

class OpenAILLM:
    def __init__(self, model: str, api_key: str, seed: int | None = None):
        from langchain_openai import ChatOpenAI
        self._llm = ChatOpenAI(model=model, api_key=api_key, temperature=0, seed=seed)

    def complete_json(self, system: str, user: str, schema: type[BaseModel]) -> BaseModel:
        structured = self._llm.with_structured_output(schema)
        return structured.invoke([("system", system), ("human", user)])

class FakeLLM:
    """Deterministic stand-in. Returns a canned schema instance keyed by schema name,
    else an empty instance (e.g. FindingList())."""
    def __init__(self, canned: dict[str, BaseModel] | None = None):
        self.canned = canned or {}

    def complete_json(self, system: str, user: str, schema: type[BaseModel]) -> BaseModel:
        if schema.__name__ in self.canned:
            return self.canned[schema.__name__]
        try:
            return schema()  # works for FindingList / ReviewPlan (defaults)
        except Exception:
            return schema.model_construct()

def get_llm() -> LLMClient:
    s = get_settings()
    if s.mock_llm:
        return FakeLLM()
    return OpenAILLM(s.openai_chat_model, s.openai_api_key or "", seed=s.llm_seed)
