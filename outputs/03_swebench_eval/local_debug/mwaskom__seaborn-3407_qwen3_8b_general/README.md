# Local Model Failure - mwaskom__seaborn-3407 - Qwen3 8B General Prompt

## Model
ollama_chat/qwen3:8b

## Issue
pairplot raises KeyError with MultiIndex DataFrame.

## Observed Behavior
The model initially failed to produce a structured tool call, then found seaborn/axisgrid.py but entered an empty git diff loop without editing the source.

## Failure Type
- Tool-call start instability
- Relevant file discovery
- Empty diff loop
- No valid patch produced

## Status
No valid patch was produced by the general prompt run.
