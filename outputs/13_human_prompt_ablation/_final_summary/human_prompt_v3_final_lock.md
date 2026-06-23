# Human-Prompt v3 Final Lock

Generated: 2026-06-07 15:23:32

Run completed: **50/50**
Resolved: **1/50**

## Outcome Counts

- no_patch: 37
- unresolved: 11
- resolved: 1
- patch_eval_error: 1

## Key Comparison

- Human-prompt single-shot qwen3_8b_human_prompt_v3: **1/50 resolved**
- Failure-guided repair pipeline: **50/50 resolved**

## Interpretation

The standardized human-engineered prompt alone was insufficient for reliable SWE-bench repair. Most failures were no-patch/no-prediction outcomes, with several incorrect patches that remained unresolved. This supports the need for a failure-guided repair and validation loop.