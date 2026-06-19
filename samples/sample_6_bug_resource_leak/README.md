# Sample 6 — Bug: Resource Leak (unclosed file)

## Purpose
Adds `read_config` that opens a file but never closes it.

## Expected Finding Types
- **Bug (resource leak):** the file handle is never closed; on errors or in long-
  running processes this leaks descriptors. Fix: use a `with open(...) as f:` block.

## Source Agent
`bug_openai`; Ruff (SIM115) may also flag the unmanaged `open`.
