from __future__ import annotations
import os
from typing import Protocol, runtime_checkable
from pydantic import BaseModel
from ..config import get_settings

@runtime_checkable
class SecurityLLMClient(Protocol):
    def complete_json(self, system: str, user: str, schema: type[BaseModel]) -> BaseModel: ...

class NebiusSecurityLLM:
    def __init__(self, model: str, api_key: str, seed: int | None = None):
        try:
            from langchain_nebius import ChatNebius
            self._llm = ChatNebius(model=model, api_key=api_key, temperature=0, seed=seed)
        except ImportError:
            # OpenAI-compatible fallback (Nebius Token Factory exposes OpenAI API).
            from langchain_openai import ChatOpenAI
            self._llm = ChatOpenAI(
                model=model, api_key=api_key, temperature=0, seed=seed,
                base_url="https://api.studio.nebius.ai/v1",
            )

    def complete_json(self, system: str, user: str, schema: type[BaseModel]) -> BaseModel:
        return self._llm.with_structured_output(schema).invoke(
            [("system", system), ("human", user)])

class FakeSecurityLLM:
    def __init__(self, canned: BaseModel | None = None):
        self.canned = canned

    def complete_json(self, system: str, user: str, schema: type[BaseModel]) -> BaseModel:
        if self.canned is not None and isinstance(self.canned, schema):
            return self.canned
        return schema()

# Nebius Token Factory security model. Overridable via NEBIUS_SECURITY_MODEL.
# (The earlier Qwen2.5-Coder-32B-Instruct was retired from Nebius — 404.)
NEBIUS_SECURITY_MODEL = os.getenv(
    "NEBIUS_SECURITY_MODEL", "meta-llama/Llama-3.3-70B-Instruct")

def get_security_llm() -> tuple[SecurityLLMClient, str]:
    s = get_settings()
    if s.mock_llm or not s.nebius_api_key:
        return FakeSecurityLLM(), "fake"
    return NebiusSecurityLLM(NEBIUS_SECURITY_MODEL, s.nebius_api_key, seed=s.llm_seed), "nebius"
