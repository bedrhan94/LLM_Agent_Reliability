# Local Model Failure - matplotlib__matplotlib-23476 - Qwen3 8B General Prompt

## Model
ollama_chat/qwen3:8b

## Prompt Type
General SWE-bench prompt

## Issue
DPI of a figure is doubled after unpickling on M1 Mac.

## Observed Behavior
The model found likely files such as `lib/matplotlib/figure.py` and `lib/matplotlib/backends/backend_macosx.py`, but did not inspect focused source ranges or modify any source file.

It repeatedly executed `git diff`, which remained empty. Later, it deviated from the required `/testbed` working directory and attempted invalid commands such as:

- `cd /test`
- `pip install -e /path/to/matplotlib`

## Failure Type
- Tool calling works
- Repository/file discovery works
- Premature git diff
- No edit performed
- Empty diff loop
- Working-directory rule violation
- Hallucinated path command

## Status
No valid patch was produced by the general prompt run.
