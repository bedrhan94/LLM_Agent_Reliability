# Budgeted A2 Rerun Pilot Protocol

Generated: 2026-06-12T22:49:36

## Purpose

This pilot creates real prospective logs for a 10-instance A2 rerun. The goal is to answer the reviewer-critical question:

> How much intervention budget is needed for guided HITL repair?

## Pilot target file

`/home/user/llm_agent_reliability/outputs/23_budgeted_a2_rerun_pilot/budgeted_a2_pilot10_targets.csv`

## Attempt log file

`/home/user/llm_agent_reliability/outputs/23_budgeted_a2_rerun_pilot/budgeted_a2_attempt_log.csv`

## Rules

1. Do not edit the attempt log manually unless correcting a typo.
2. Log every attempt, including failed attempts.
3. Log human time honestly.
4. Do not invent token/cost values.
5. If token usage is unavailable for local model runs, leave it out.
6. Each attempt must have:
   - intervention_type
   - patch_author_source
   - local_test_result
   - swebench_resolved if evaluation was run
7. Stop conditions for each instance:
   - resolved by SWE-bench evaluation, or
   - max_attempts reached, or
   - manual stop with reason.

## Recommended budget

For the pilot:
- max_attempts_per_instance: 5
- max_human_minutes_per_instance: 30

This is a pilot measurement, not a full replacement for the existing retrospective A2 evidence.

## Intervention type vocabulary

Use one of:
- failure_inspection
- localization_guidance
- prompt_refinement
- targeted_patch_construction
- validation_and_submission
- other

## Patch author source vocabulary

Use one of:
- model_only
- human_only
- mixed_model_human
- no_patch
- unknown

## Human role vocabulary

Use one of:
- failure_analyst
- prompt_designer
- patch_editor
- validator
- mixed
