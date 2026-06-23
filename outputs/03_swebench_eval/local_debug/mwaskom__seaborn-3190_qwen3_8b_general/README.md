# Local Model Failure - mwaskom__seaborn-3190 - Qwen3 8B General Prompt

## Model
ollama_chat/qwen3:8b

## Issue
Color mapping fails with boolean data.

## Observed Behavior
The model performed a shallow repository inspection with `find`, then repeatedly called `git diff` without locating the relevant source files or producing an edit.

## Failure Type
- Tool calling works
- Shallow repository inspection
- Empty diff loop
- No valid patch produced

## Status
No valid patch was produced by the general prompt run.
