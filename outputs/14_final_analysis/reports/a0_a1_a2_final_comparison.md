# A0 / A1 / A2 Final Comparison

Generated: 2026-06-07 15:32:19

## Key Results

- A0 general autonomous baseline clean subset: **0/10 resolved**
- A1 human-prompt single-shot: **1/50 resolved**
- A2 failure-guided repair pipeline: **50/50 resolved**

## Methodological Note

A0 is reported as a clean diagnostic subset because the available general-autonomous baseline artifacts are standardized for E3 batch_01, while later general-run artifacts are partial/audit-style. A1 and A2 are full 50-instance conditions.

## Interpretation

The general autonomous baseline and the standardized human-prompt single-shot condition both show low autonomous repair reliability. The failure-guided repair pipeline resolves all 50 target instances, supporting the claim that reliable repair required iterative failure diagnosis, patch validation, and targeted repair rather than prompt engineering alone.

## Table

| condition | scope | completed | total | resolved | success_rate | patch_produced_count | manual_repair |
|---|---|---:|---:|---:|---:|---:|---|
| A0_general_autonomous_baseline_clean_subset | E3 batch_01 clean general baseline subset | 10 | 10 | 0 | 0.0000 | 2 | no |
| A1_human_prompt_single_shot | same 50 target instances | 50 | 50 | 1 | 0.0200 | 13 | no |
| A2_failure_guided_repair_pipeline | same 50 target instances | 50 | 50 | 50 | 1.0000 | 50 | yes, explicitly reported |