# Repaired v2 Evaluation - matplotlib__matplotlib-23476

## Instance
matplotlib__matplotlib-23476

## Issue
DPI of a figure is doubled after unpickling on M1 Mac / MacOSX backend.

## General Prompt Behavior
The local Qwen3 8B model found likely files such as `figure.py` and `backend_macosx.py`, but did not produce a valid source-code edit. It entered an empty-diff loop and later attempted invalid paths such as `/test`.

## Repaired v1
The first repair attempted to preserve `_original_dpi` inside `FigureCanvasBase`. This patch applied cleanly and did not cause regressions, but it did not pass the target test. The unpickled figure still had the scaled DPI value.

## Repaired v2 Result
- completed_instances: 1
- resolved_instances: 1
- unresolved_instances: 0
- error_instances: 0

## Final Patch Idea
In `Figure.__getstate__()`, if `_original_dpi` exists, write it into the pickled `_dpi` field before serialization. This prevents device-pixel-ratio-scaled DPI from being stored and reapplied after unpickling.

## Interpretation
This case demonstrates a repair-localization failure pattern. The first repair targeted canvas initialization, but the failing test showed that the real issue was the serialized figure state. The v2 repair fixed the pickle state directly and passed SWE-bench.
