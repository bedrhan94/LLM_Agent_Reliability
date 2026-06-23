# Local Model Failure - astropy__astropy-14365 - Qwen3 8B General Prompt

## Model
ollama_chat/qwen3:8b

## Issue
ascii.qdp Table format assumes QDP commands are upper case.

## Observed Behavior
The model found the relevant files `astropy/io/ascii/qdp.py` and `astropy/io/ascii/tests/test_qdp.py`, but did not produce a source-code edit. It moved into repeated empty `git diff` checks.

## Failure Type
- Tool calling works
- Relevant file discovery works
- No edit performed
- Empty diff loop

## Status
No valid patch was produced by the general prompt run.
