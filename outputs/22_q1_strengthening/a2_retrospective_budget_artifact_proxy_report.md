# A2 Retrospective Budget Artifact Proxy Report

Generated: 2026-06-12T22:20:24

## Purpose

This report tries to strengthen the reviewer-facing A2 analysis without fabricating missing budget data.
It scans existing retrospective artifacts and extracts artifact-count proxies per A2 instance.

## Critical boundary

- These are not exact iteration counts.
- These are not human-time measurements.
- These are not token/cost measurements.
- They are filename/path-based retrospective artifact proxies.
- Exact A2 budget analysis still requires a prospective logged re-run.

## Summary

- total_a2_rows: 50
- rows_with_any_filename_matched_artifact: 50
- rows_with_patch_or_diff_files: 50
- rows_with_eval_or_status_files: 50
- rows_with_trajectory_files: 50
- rows_with_no_matching_artifacts_by_filename: 0
- evidence_level::patch_plus_eval_artifacts_found: 50
- patch_or_diff_count_bin::0: 0
- patch_or_diff_count_bin::1: 0
- patch_or_diff_count_bin::2-3: 3
- patch_or_diff_count_bin::4+: 47

## Interpretation

The proxy table can support claims about artifact availability and patch/evaluation evidence density.
It cannot support claims such as 'instance X required exactly N iterations' unless independently verified from full attempt logs.

## Outputs

- `/home/user/llm_agent_reliability/outputs/22_q1_strengthening/a2_retrospective_budget_artifact_proxy.csv`
- `/home/user/llm_agent_reliability/outputs/22_q1_strengthening/a2_retrospective_budget_artifact_proxy_summary.csv`
