# Local Model Failure - psf__requests-1963 - Qwen3 8B General Prompt

## Model
ollama_chat/qwen3:8b

## Issue
Session.resolve_redirects copies the original request for all subsequent redirects, causing incorrect method preservation after mixed 303 and 307 redirects.

## Observed Behavior
The model initially failed to produce a structured tool call, then only listed the repository root. The run was interrupted before a valid patch was produced.

## Failure Type
- Tool-call start instability
- Shallow repository inspection
- No valid patch produced

## Status
No valid patch was produced by the general prompt run.
