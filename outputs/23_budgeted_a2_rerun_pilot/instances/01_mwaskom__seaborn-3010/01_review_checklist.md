# Budgeted A2 Review Checklist

Generated: 2026-06-12T22:52:45

## Instance

- instance_id: `mwaskom__seaborn-3010`
- pilot_order: `1`
- repository: `mwaskom`
- provenance_block: `pilot20_manual_targeted_repairs`

## What to do now

1. Inspect copied artifacts in: `/home/user/llm_agent_reliability/outputs/23_budgeted_a2_rerun_pilot/instances/01_mwaskom__seaborn-3010/00_existing_artifacts`
2. Identify failed behavior / failure mode / suspected file or function.
3. Do not claim resolved until an actual test or SWE-bench evaluation confirms it.
4. After real inspection, log one attempt with `28_log_budgeted_a2_attempt.py`.

## Example log command template

python scripts/q1_expansion/28_log_budgeted_a2_attempt.py \
  --instance_id "mwaskom__seaborn-3010" \
  --intervention_type failure_inspection \
  --patch_author_source no_patch \
  --human_role failure_analyst \
  --elapsed_minutes GERCEK_DAKIKA \
  --prompt_or_action_summary "Inspected prior artifacts and identified suspected failure/localization." \
  --files_inspected "BURAYA_GERCEK_DOSYALAR" \
  --local_test_result not_run \
  --swebench_resolved not_run \
  --notes "BURAYA_KISA_NOT"

## Copied artifacts

- `outputs/13_human_prompt_ablation/runs/single_shot_v1/raw_logs/mwaskom__seaborn-3010.qwen3_8b_human_prompt_v3.log` -> `outputs/23_budgeted_a2_rerun_pilot/instances/01_mwaskom__seaborn-3010/00_existing_artifacts/mwaskom__seaborn-3010.qwen3_8b_human_prompt_v3.log`
- `outputs/13_human_prompt_ablation/runs/single_shot_v1/raw_trajs/mwaskom__seaborn-3010.qwen3_8b_human_prompt_v3.traj.json` -> `outputs/23_budgeted_a2_rerun_pilot/instances/01_mwaskom__seaborn-3010/00_existing_artifacts/mwaskom__seaborn-3010.qwen3_8b_human_prompt_v3.traj.json`
- `outputs/13_human_prompt_ablation/runs/single_shot_v1/patches/mwaskom__seaborn-3010.qwen3_8b_human_prompt_v3.patch` -> `outputs/23_budgeted_a2_rerun_pilot/instances/01_mwaskom__seaborn-3010/00_existing_artifacts/mwaskom__seaborn-3010.qwen3_8b_human_prompt_v3.patch`
- `outputs/13_human_prompt_ablation/runs/single_shot_v1/predictions/mwaskom__seaborn-3010.qwen3_8b_human_prompt_v3.predictions.jsonl` -> `outputs/23_budgeted_a2_rerun_pilot/instances/01_mwaskom__seaborn-3010/00_existing_artifacts/mwaskom__seaborn-3010.qwen3_8b_human_prompt_v3.predictions.jsonl`
- `outputs/13_human_prompt_ablation/runs/single_shot_v1/meta/mwaskom__seaborn-3010.qwen3_8b_human_prompt_v3.status.txt` -> `outputs/23_budgeted_a2_rerun_pilot/instances/01_mwaskom__seaborn-3010/00_existing_artifacts/mwaskom__seaborn-3010.qwen3_8b_human_prompt_v3.status.txt`
- `outputs/13_human_prompt_ablation/runs/single_shot_v1/meta/mwaskom__seaborn-3010.qwen3_8b_human_prompt_v3.analysis.json` -> `outputs/23_budgeted_a2_rerun_pilot/instances/01_mwaskom__seaborn-3010/00_existing_artifacts/mwaskom__seaborn-3010.qwen3_8b_human_prompt_v3.analysis.json`

## Missing artifacts

- none
