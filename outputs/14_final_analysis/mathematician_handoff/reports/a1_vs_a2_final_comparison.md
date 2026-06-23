# A1 vs A2 Final Comparison

Generated: 2026-06-07 15:25:23

## Summary

- A1 human-prompt single-shot: **1/50 resolved**
- A2 failure-guided repair pipeline: **50/50 resolved**

## Interpretation

The standardized human-engineered prompt alone achieved very low repair success. In contrast, the failure-guided repair pipeline resolved all 50 target instances. This supports the claim that prompt engineering alone was insufficient, and that iterative failure analysis, patch validation, and targeted repair were necessary for reliable repair performance.

## Table

| condition | completed | total | resolved | success_rate | manual_repair |
|---|---:|---:|---:|---:|---|
| A1_human_prompt_single_shot | 50 | 50 | 1 | 0.0200 | no |
| A2_failure_guided_repair_pipeline | 50 | 50 | 50 | 1.0000 | yes, explicitly reported |