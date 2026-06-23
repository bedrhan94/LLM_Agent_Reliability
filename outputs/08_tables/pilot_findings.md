# Pilot Findings - LLM Agent Reliability

## Scope

This pilot evaluated LLM software agents and repaired patches on selected SWE-bench Lite instances.

Evaluated instances:
- django__django-13551
- django__django-11099
- matplotlib__matplotlib-25498
- matplotlib__matplotlib-23476
- pallets__flask-4045

## Key Findings

### 1. Brittle Patch Failure

In `django__django-13551`, the API agent understood that the password reset token hash should include email information. However, it used direct `user.email` access, which is brittle for custom user models. The raw patch was unresolved, while a repaired patch using robust email field access passed SWE-bench.

### 2. Edit Loop / Escaping Failure

In `django__django-11099`, the API agent understood the regex anchoring issue but failed during code editing due to backslash escaping problems. A repaired patch using a valid unified diff passed SWE-bench.

### 3. Local Tool-Calling Protocol Mismatch

The local `qwen2.5-coder:7b` model returned JSON-like tool intent in normal content but did not populate structured `tool_calls`, so it was incompatible with the current mini-swe-agent tool-call loop.

### 4. Prompt-Control Sensitivity

The local `qwen3:8b` model could produce structured tool calls. Under general prompts it often entered empty-diff loops, while targeted prompts or manual repair steps could convert failures into resolved patches.

### 5. Repair Quality and Regression Risk

For `matplotlib__matplotlib-25498`, repair v1 fixed the target behavior but caused regressions. Repair v2 added a safer condition and passed SWE-bench.

### 6. Repair Localization Failure

For `matplotlib__matplotlib-23476`, repair v1 modified canvas initialization but missed the actual serialized DPI state. Repair v2 fixed `Figure.__getstate__()` and passed SWE-bench.

### 7. Partial Repair and Overcorrection

For `pallets__flask-4045`, repair v1 fixed the blueprint-name validation but left endpoint behavior unresolved. Repair v2 removed too much endpoint validation. Repair v3 balanced both requirements and passed SWE-bench.

## Main Interpretation

The pilot suggests that LLM agent reliability cannot be evaluated only by final resolved/unresolved status. It is also important to track:
- conceptual understanding,
- tool-call compatibility,
- edit execution reliability,
- patch robustness,
- repairability,
- prompt/control sensitivity,
- regression risk,
- repair localization quality,
- partial repair,
- overcorrection.

## Current Pilot Result Summary

- `django__django-13551`: raw API patch unresolved, repaired patch resolved.
- `django__django-11099`: API run failed due to edit/escaping loop, repaired patch resolved, local Qwen3 targeted prompt resolved.
- `matplotlib__matplotlib-25498`: local general prompt failed with empty-diff loop, repair v1 unresolved due to regressions, repair v2 resolved.
- `matplotlib__matplotlib-23476`: local general prompt failed with empty-diff/wrong-path loop, repair v1 unresolved due to wrong repair location, repair v2 resolved.
- `pallets__flask-4045`: local general prompt failed with empty-diff loop, repair v1 partial, repair v2 overcorrected, repair v3 resolved.
