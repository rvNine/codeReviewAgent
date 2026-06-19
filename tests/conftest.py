import os

# Force fake providers BEFORE review_agent.config is imported anywhere, so that
# get_settings() decides mock_llm / mock_vector from these flags and never the
# real API keys that may be present in this shell environment.
os.environ.setdefault("MOCK_LLM", "1")
os.environ["MOCK_LLM"] = "1"
os.environ["MOCK_VECTOR"] = "1"

# Clear any cached settings so the flags take effect even if config was imported
# (transitively) before this conftest ran.
try:
    from review_agent.config import get_settings
    get_settings.cache_clear()
except Exception:
    pass
