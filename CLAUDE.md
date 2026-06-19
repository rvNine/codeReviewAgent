# Claude Code Instructions

You are implementing a LangGraph-based multi-agent Code Review Agent.

Core requirements:
- Use OpenAI as the primary LLM for planning, bug review, test review, aggregation, and report writing.
- Use Nebius Token Factory for the Security Reviewer Agent model call.
- Use Pinecone only as retrieval memory, not as a replacement for LLM reasoning.
- Use LangGraph for stateful control flow, retries, checkpoints, and human approval interrupts.
- Never run tests, package installs, or write/post output without an explicit approval path.
- Redact secrets before sending content to OpenAI, Nebius, or Pinecone.
- Every agent must return structured JSON validated by Pydantic.
- Include mocked model tests so CI can run without API keys.
- Implement error handling for missing tools, model failures, Pinecone failures, and invalid JSON.

Coding rules:
- Keep modules small and typed.
- Add tests with each new feature.
- Prefer deterministic helper functions over hidden prompt logic.
- Do not auto-apply patches or modify reviewed repositories.
- Reports go only to the configured output directory.


