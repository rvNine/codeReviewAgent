# Code Review Report — review_b7a9b6a5

## 1. Executive Summary
Status: **completed**. Total findings: 34 (low:34). Retrieval degraded: False.

## 2. Run Metadata
- Repo: AgenticAI  Base: 4b825dc642cb6eb9a060e54bf8d69288fbee4904  Head: None
- Providers: OpenAI (planner/bug/test/aggregator), Nebius (security: nebius), Pinecone (on)

## 3. Review Plan & Approval
```json
{
  "review_mode": "deep",
  "agents_to_run": [
    "bug_openai",
    "security_nebius",
    "test_openai"
  ],
  "tools_to_run": [
    "ruff",
    "bandit",
    "semgrep"
  ],
  "risky_commands": [],
  "requires_human_approval": true,
  "approval_reason": "",
  "context_strategy": {}
}
```

## 4. Files Reviewed

## 5. Static Tool Summary
- ruff: success (535 findings)
- bandit: success (0 findings)
- semgrep: skipped (0 findings)

## 6. Pinecone Retrieval Summary
```json
{
  "degraded": false,
  "retrieved": 0
}
```

## 7. Prioritized Findings
- **[LOW]** Redefinition of unused `math` from cell 20, line 3: `math` redefined here (conf 0.60) — `/home/ravi/Projects/AgenticAI/GenAcademy/Mastering-Agentic-AI-Week1/Langchain Basics/Langchain_Fundamentals.ipynb:3`
  - Evidence: Redefinition of unused `math` from cell 20, line 3: `math` redefined here
  - Impact: Lint/style issue.
  - Fix: Resolve F811.
- **[LOW]** Multiple imports on one line (conf 0.60) — `/home/ravi/Projects/AgenticAI/GenAcademy/Mastering-Agentic-AI-Week1/Langchain Basics/Medical_Image_Structured_Output.ipynb:1`
  - Evidence: Multiple imports on one line
  - Impact: Lint/style issue.
  - Fix: Resolve E401.
- **[LOW]** `langchain_core.prompts.ChatPromptTemplate` imported but unused (conf 0.60) — `/home/ravi/Projects/AgenticAI/GenAcademy/Mastering-Agentic-AI-Week2/Week2-Session1/1_rag_pipeline.ipynb:9`
  - Evidence: `langchain_core.prompts.ChatPromptTemplate` imported but unused
  - Impact: Lint/style issue.
  - Fix: Resolve F401.
- **[LOW]** `langchain_core.documents.Document` imported but unused (conf 0.60) — `/home/ravi/Projects/AgenticAI/GenAcademy/Mastering-Agentic-AI-Week2/Week2-Session1/2_metadata_filtering.ipynb:7`
  - Evidence: `langchain_core.documents.Document` imported but unused
  - Impact: Lint/style issue.
  - Fix: Resolve F401.
- **[LOW]** Module level import not at top of cell (conf 0.60) — `/home/ravi/Projects/AgenticAI/GenAcademy/Mastering-Agentic-AI-Week2/Week2-Session2/Customer_Support_Agent_Tool_Loadout/app.ipynb:10`
  - Evidence: Module level import not at top of cell
  - Impact: Lint/style issue.
  - Fix: Resolve E402.
- **[LOW]** `data.mock_stores.MOCK_ORDERS` imported but unused (conf 0.60) — `/home/ravi/Projects/AgenticAI/GenAcademy/Mastering-Agentic-AI-Week2/Week2-Session2/Customer_Support_Agent_Tool_Loadout/tools/refunds.py:5`
  - Evidence: `data.mock_stores.MOCK_ORDERS` imported but unused
  - Impact: Lint/style issue.
  - Fix: Resolve F401.
- **[LOW]** `argparse` imported but unused (conf 0.60) — `/home/ravi/Projects/AgenticAI/GenAcademy/Mastering-Agentic-AI-Week2/Week2-Session2/graph_rag/graph_rag.ipynb:2`
  - Evidence: `argparse` imported but unused
  - Impact: Lint/style issue.
  - Fix: Resolve F401.
- **[LOW]** `langchain_core.documents.Document` imported but unused (conf 0.60) — `/home/ravi/Projects/AgenticAI/GenAcademy/Mastering-Agentic-AI-Week2/Week2-Session2/graph_rag/graph_rag.ipynb:11`
  - Evidence: `langchain_core.documents.Document` imported but unused
  - Impact: Lint/style issue.
  - Fix: Resolve F401.
- **[LOW]** `langchain.messages.AIMessage` imported but unused (conf 0.60) — `/home/ravi/Projects/AgenticAI/GenAcademy/Mastering-Agentic-AI-Week3/Session1/langgraph/1_Langgraph_React_Agent.ipynb:1`
  - Evidence: `langchain.messages.AIMessage` imported but unused
  - Impact: Lint/style issue.
  - Fix: Resolve F401.
- **[LOW]** f-string without any placeholders (conf 0.60) — `/home/ravi/Projects/AgenticAI/GenAcademy/Mastering-Agentic-AI-Week3/Session1/langgraph/1_Langgraph_React_Agent.ipynb:16`
  - Evidence: f-string without any placeholders
  - Impact: Lint/style issue.
  - Fix: Resolve F541.
- **[LOW]** Multiple imports on one line (conf 0.60) — `/home/ravi/Projects/AgenticAI/GenAcademy/Mastering-Agentic-AI-Week3/Session2/Deep Agent/gtm_deep_agent.ipynb:1`
  - Evidence: Multiple imports on one line
  - Impact: Lint/style issue.
  - Fix: Resolve E401.
- **[LOW]** `..corpus.Corpus` imported but unused (conf 0.60) — `/home/ravi/Projects/AgenticAI/ResearchAgent/AgenticAIResearcher/src/agentic_query/slices/uc01.py:5`
  - Evidence: `..corpus.Corpus` imported but unused
  - Impact: Lint/style issue.
  - Fix: Resolve F401.
- **[LOW]** `..index.Index` imported but unused (conf 0.60) — `/home/ravi/Projects/AgenticAI/ResearchAgent/AgenticAIResearcher/src/agentic_query/slices/uc14.py:7`
  - Evidence: `..index.Index` imported but unused
  - Impact: Lint/style issue.
  - Fix: Resolve F401.
- **[LOW]** `agentic_query.corpus.Paper` imported but unused (conf 0.60) — `/home/ravi/Projects/AgenticAI/ResearchAgent/AgenticAIResearcher/tests/test_engine.py:4`
  - Evidence: `agentic_query.corpus.Paper` imported but unused
  - Impact: Lint/style issue.
  - Fix: Resolve F401.
- **[LOW]** `pathlib.Path` imported but unused (conf 0.60) — `/home/ravi/Projects/AgenticAI/ResearchAgent/AgenticAIResearcher/tests/test_index.py:2`
  - Evidence: `pathlib.Path` imported but unused
  - Impact: Lint/style issue.
  - Fix: Resolve F401.
- **[LOW]** `pathlib.Path` imported but unused (conf 0.60) — `/home/ravi/Projects/AgenticAI/ResearchAgent/AgenticAIResearcher/tests/test_mmr.py:2`
  - Evidence: `pathlib.Path` imported but unused
  - Impact: Lint/style issue.
  - Fix: Resolve F401.
- **[LOW]** Local variable `res` is assigned to but never used (conf 0.60) — `/home/ravi/Projects/AgenticAI/ResearchAgent/AgenticAIResearcher/tests/test_retrieve.py:47`
  - Evidence: Local variable `res` is assigned to but never used
  - Impact: Lint/style issue.
  - Fix: Resolve F841.
- **[LOW]** `pathlib.Path` imported but unused (conf 0.60) — `/home/ravi/Projects/AgenticAI/ResearchAgent/AgenticAIResearcher/tests/test_retrieve.py:2`
  - Evidence: `pathlib.Path` imported but unused
  - Impact: Lint/style issue.
  - Fix: Resolve F401.
- **[LOW]** Module level import not at top of file (conf 0.60) — `/home/ravi/Projects/AgenticAI/ResearchAgent/AgenticAIResearcher/tests/test_route.py:24`
  - Evidence: Module level import not at top of file
  - Impact: Lint/style issue.
  - Fix: Resolve E402.
- **[LOW]** `agentic_query.corpus.Paper` imported but unused (conf 0.60) — `/home/ravi/Projects/AgenticAI/ResearchAgent/AgenticAIResearcher/tests/test_server_errors.py:7`
  - Evidence: `agentic_query.corpus.Paper` imported but unused
  - Impact: Lint/style issue.
  - Fix: Resolve F401.
- **[LOW]** Module level import not at top of file (conf 0.60) — `/home/ravi/Projects/AgenticAI/ResearchAgent/AgenticAIResearcher/tests/test_stubs.py:37`
  - Evidence: Module level import not at top of file
  - Impact: Lint/style issue.
  - Fix: Resolve E402.
- **[LOW]** Module level import not at top of file (conf 0.60) — `/home/ravi/Projects/AgenticAI/ResearchAgent/Corpusbuilder/corpus_builder/dedupe.py:115`
  - Evidence: Module level import not at top of file
  - Impact: Lint/style issue.
  - Fix: Resolve E402.
- **[LOW]** `os` imported but unused (conf 0.60) — `/home/ravi/Projects/AgenticAI/ResearchAgent/Corpusbuilder/tests/test_config.py:1`
  - Evidence: `os` imported but unused
  - Impact: Lint/style issue.
  - Fix: Resolve F401.
- **[LOW]** Module level import not at top of file (conf 0.60) — `/home/ravi/Projects/AgenticAI/ResearchAgent/Corpusbuilder/tests/test_dedupe_idempotency.py:27`
  - Evidence: Module level import not at top of file
  - Impact: Lint/style issue.
  - Fix: Resolve E402.
- **[LOW]** Module level import not at top of file (conf 0.60) — `/home/ravi/Projects/AgenticAI/ResearchAgent/Corpusbuilder/tests/test_dedupe_keys.py:26`
  - Evidence: Module level import not at top of file
  - Impact: Lint/style issue.
  - Fix: Resolve E402.
- **[LOW]** Module level import not at top of file (conf 0.60) — `/home/ravi/Projects/AgenticAI/ResearchAgent/Corpusbuilder/tests/test_dedupe_merge.py:81`
  - Evidence: Module level import not at top of file
  - Impact: Lint/style issue.
  - Fix: Resolve E402.
- **[LOW]** Module level import not at top of file (conf 0.60) — `/home/ravi/Projects/AgenticAI/ResearchAgent/Corpusbuilder/tests/test_dedupe_resolvers.py:17`
  - Evidence: Module level import not at top of file
  - Impact: Lint/style issue.
  - Fix: Resolve E402.
- **[LOW]** Module level import not at top of file (conf 0.60) — `/home/ravi/Projects/AgenticAI/ResearchAgent/Corpusbuilder/tests/test_normalize_openalex.py:19`
  - Evidence: Module level import not at top of file
  - Impact: Lint/style issue.
  - Fix: Resolve E402.
- **[LOW]** `typing.Any` imported but unused (conf 0.60) — `/home/ravi/Projects/AgenticAI/fdip_rag/fin_rag/agent/nodes.py:3`
  - Evidence: `typing.Any` imported but unused
  - Impact: Lint/style issue.
  - Fix: Resolve F401.
- **[LOW]** Module level import not at top of file (conf 0.60) — `/home/ravi/Projects/AgenticAI/fdip_rag/ui/streamlit_app.py:12`
  - Evidence: Module level import not at top of file
  - Impact: Lint/style issue.
  - Fix: Resolve E402.
- **[LOW]** Add unit tests for unused imports (conf 0.50) — `/home/ravi/Projects/AgenticAI/GenAcademy/Mastering-Agentic-AI-Week1/Langchain Basics/Langchain_Fundamentals.ipynb:1`
  - Evidence: Multiple unused imports detected.
  - Impact: Potential for cleaner code and better maintainability.
  - Fix: Implement unit tests to check for unused imports in the codebase.
- **[LOW]** Add tests for linting issues in Medical_Image_Structured_Output (conf 0.50) — `/home/ravi/Projects/AgenticAI/GenAcademy/Mastering-Agentic-AI-Week1/Langchain Basics/Medical_Image_Structured_Output.ipynb:1`
  - Evidence: Multiple imports on one line detected.
  - Impact: Improves code readability and adherence to style guidelines.
  - Fix: Create tests to ensure linting rules are followed in the notebook.
- **[LOW]** Add tests for unused imports in Week2-Session1 notebooks (conf 0.50) — `/home/ravi/Projects/AgenticAI/GenAcademy/Mastering-Agentic-AI-Week2/Week2-Session1/1_rag_pipeline.ipynb:9`
  - Evidence: Unused imports detected in the notebook.
  - Impact: Enhances code quality and maintainability.
  - Fix: Implement tests to check for unused imports in the Week2-Session1 notebooks.
- **[LOW]** Add tests for linting issues in Customer_Support_Agent_Tool_Loadout (conf 0.50) — `/home/ravi/Projects/AgenticAI/GenAcademy/Mastering-Agentic-AI-Week2/Week2-Session2/Customer_Support_Agent_Tool_Loadout/app.ipynb:9`
  - Evidence: Module level import not at top of cell detected.
  - Impact: Improves code readability and adherence to style guidelines.
  - Fix: Create tests to ensure linting rules are followed in the Customer Support Agent Tool Loadout notebook.

## 8. Security Findings (Nebius)

## 9. Bug & Anti-pattern Findings (OpenAI)

## 10. Test Coverage Recommendations (OpenAI)
- **[LOW]** Add unit tests for unused imports (conf 0.50) — `/home/ravi/Projects/AgenticAI/GenAcademy/Mastering-Agentic-AI-Week1/Langchain Basics/Langchain_Fundamentals.ipynb:1`
  - Evidence: Multiple unused imports detected.
  - Impact: Potential for cleaner code and better maintainability.
  - Fix: Implement unit tests to check for unused imports in the codebase.
- **[LOW]** Add tests for linting issues in Medical_Image_Structured_Output (conf 0.50) — `/home/ravi/Projects/AgenticAI/GenAcademy/Mastering-Agentic-AI-Week1/Langchain Basics/Medical_Image_Structured_Output.ipynb:1`
  - Evidence: Multiple imports on one line detected.
  - Impact: Improves code readability and adherence to style guidelines.
  - Fix: Create tests to ensure linting rules are followed in the notebook.
- **[LOW]** Add tests for unused imports in Week2-Session1 notebooks (conf 0.50) — `/home/ravi/Projects/AgenticAI/GenAcademy/Mastering-Agentic-AI-Week2/Week2-Session1/1_rag_pipeline.ipynb:9`
  - Evidence: Unused imports detected in the notebook.
  - Impact: Enhances code quality and maintainability.
  - Fix: Implement tests to check for unused imports in the Week2-Session1 notebooks.
- **[LOW]** Add tests for linting issues in Customer_Support_Agent_Tool_Loadout (conf 0.50) — `/home/ravi/Projects/AgenticAI/GenAcademy/Mastering-Agentic-AI-Week2/Week2-Session2/Customer_Support_Agent_Tool_Loadout/app.ipynb:9`
  - Evidence: Module level import not at top of cell detected.
  - Impact: Improves code readability and adherence to style guidelines.
  - Fix: Create tests to ensure linting rules are followed in the Customer Support Agent Tool Loadout notebook.

## 11. Human Escalation Log
- plan_approval: approve — 
- final_write: write — 

## 12. Tool Failures & Degraded-Mode Notes

## 13. Appendix: Raw Finding IDs
- ruff_3 :: /home/ravi/Projects/AgenticAI/GenAcademy/Mastering-Agentic-AI-Week1/Langchain Basics/Langchain_Fundamentals.ipynb:3:maintainability:F811
- ruff_4 :: /home/ravi/Projects/AgenticAI/GenAcademy/Mastering-Agentic-AI-Week1/Langchain Basics/Medical_Image_Structured_Output.ipynb:1:maintainability:E401
- ruff_5 :: /home/ravi/Projects/AgenticAI/GenAcademy/Mastering-Agentic-AI-Week2/Week2-Session1/1_rag_pipeline.ipynb:9:maintainability:F401
- ruff_6 :: /home/ravi/Projects/AgenticAI/GenAcademy/Mastering-Agentic-AI-Week2/Week2-Session1/2_metadata_filtering.ipynb:7:maintainability:F401
- ruff_10 :: /home/ravi/Projects/AgenticAI/GenAcademy/Mastering-Agentic-AI-Week2/Week2-Session2/Customer_Support_Agent_Tool_Loadout/app.ipynb:10:maintainability:E402
- ruff_16 :: /home/ravi/Projects/AgenticAI/GenAcademy/Mastering-Agentic-AI-Week2/Week2-Session2/Customer_Support_Agent_Tool_Loadout/tools/refunds.py:5:maintainability:F401
- ruff_17 :: /home/ravi/Projects/AgenticAI/GenAcademy/Mastering-Agentic-AI-Week2/Week2-Session2/graph_rag/graph_rag.ipynb:2:maintainability:F401
- ruff_21 :: /home/ravi/Projects/AgenticAI/GenAcademy/Mastering-Agentic-AI-Week2/Week2-Session2/graph_rag/graph_rag.ipynb:11:maintainability:F401
- ruff_23 :: /home/ravi/Projects/AgenticAI/GenAcademy/Mastering-Agentic-AI-Week3/Session1/langgraph/1_Langgraph_React_Agent.ipynb:1:maintainability:F401
- ruff_28 :: /home/ravi/Projects/AgenticAI/GenAcademy/Mastering-Agentic-AI-Week3/Session1/langgraph/1_Langgraph_React_Agent.ipynb:16:maintainability:F541
- ruff_32 :: /home/ravi/Projects/AgenticAI/GenAcademy/Mastering-Agentic-AI-Week3/Session2/Deep Agent/gtm_deep_agent.ipynb:1:maintainability:E401
- ruff_33 :: /home/ravi/Projects/AgenticAI/ResearchAgent/AgenticAIResearcher/src/agentic_query/slices/uc01.py:5:maintainability:F401
- ruff_37 :: /home/ravi/Projects/AgenticAI/ResearchAgent/AgenticAIResearcher/src/agentic_query/slices/uc14.py:7:maintainability:F401
- ruff_40 :: /home/ravi/Projects/AgenticAI/ResearchAgent/AgenticAIResearcher/tests/test_engine.py:4:maintainability:F401
- ruff_41 :: /home/ravi/Projects/AgenticAI/ResearchAgent/AgenticAIResearcher/tests/test_index.py:2:maintainability:F401
- ruff_42 :: /home/ravi/Projects/AgenticAI/ResearchAgent/AgenticAIResearcher/tests/test_mmr.py:2:maintainability:F401
- ruff_44 :: /home/ravi/Projects/AgenticAI/ResearchAgent/AgenticAIResearcher/tests/test_retrieve.py:47:maintainability:F841
- ruff_43 :: /home/ravi/Projects/AgenticAI/ResearchAgent/AgenticAIResearcher/tests/test_retrieve.py:2:maintainability:F401
- ruff_45 :: /home/ravi/Projects/AgenticAI/ResearchAgent/AgenticAIResearcher/tests/test_route.py:24:maintainability:E402
- ruff_46 :: /home/ravi/Projects/AgenticAI/ResearchAgent/AgenticAIResearcher/tests/test_server_errors.py:7:maintainability:F401
- ruff_49 :: /home/ravi/Projects/AgenticAI/ResearchAgent/AgenticAIResearcher/tests/test_stubs.py:37:maintainability:E402
- ruff_50 :: /home/ravi/Projects/AgenticAI/ResearchAgent/Corpusbuilder/corpus_builder/dedupe.py:115:maintainability:E402
- ruff_52 :: /home/ravi/Projects/AgenticAI/ResearchAgent/Corpusbuilder/tests/test_config.py:1:maintainability:F401
- ruff_53 :: /home/ravi/Projects/AgenticAI/ResearchAgent/Corpusbuilder/tests/test_dedupe_idempotency.py:27:maintainability:E402
- ruff_57 :: /home/ravi/Projects/AgenticAI/ResearchAgent/Corpusbuilder/tests/test_dedupe_keys.py:26:maintainability:E402
- ruff_58 :: /home/ravi/Projects/AgenticAI/ResearchAgent/Corpusbuilder/tests/test_dedupe_merge.py:81:maintainability:E402
- ruff_59 :: /home/ravi/Projects/AgenticAI/ResearchAgent/Corpusbuilder/tests/test_dedupe_resolvers.py:17:maintainability:E402
- ruff_63 :: /home/ravi/Projects/AgenticAI/ResearchAgent/Corpusbuilder/tests/test_normalize_openalex.py:19:maintainability:E402
- ruff_66 :: /home/ravi/Projects/AgenticAI/fdip_rag/fin_rag/agent/nodes.py:3:maintainability:F401
- ruff_67 :: /home/ravi/Projects/AgenticAI/fdip_rag/ui/streamlit_app.py:12:maintainability:E402
- test_1 :: test_1
- test_2 :: test_2
- test_3 :: test_3
- test_4 :: test_4