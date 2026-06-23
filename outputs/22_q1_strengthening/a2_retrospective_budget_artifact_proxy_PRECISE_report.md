# A2 Retrospective Budget Artifact Proxy Report — PRECISE

Generated: 2026-06-12T22:45:37

## Why this precise version exists

The earlier broad scan could over-match repository-level terms such as `astropy` and therefore mix artifacts from different instances.
This version uses strict instance-id/path variants only and does not use generic repository tokens.

## Critical boundary

- These are still not exact iteration counts.
- These are still not human-time measurements.
- These are still not token/cost measurements.
- They are strict filename/path artifact proxies.
- Exact A2 budget analysis still requires a prospective logged re-run.

## Summary

- total_a2_rows: 50
- rows_with_any_precise_matched_artifact: 50
- rows_with_patch_or_diff_files: 50
- rows_with_eval_or_status_files: 50
- rows_with_trajectory_files: 50
- suspect_cross_instance_matches: 0
- evidence_level::patch_plus_eval_artifacts_found: 50
- patch_or_diff_file_count_bin::0: 0
- patch_or_diff_file_count_bin::1: 20
- patch_or_diff_file_count_bin::2-3: 11
- patch_or_diff_file_count_bin::4+: 19
- eval_or_status_file_count_bin::0: 0
- eval_or_status_file_count_bin::1: 37
- eval_or_status_file_count_bin::2-3: 11
- eval_or_status_file_count_bin::4+: 2
- trajectory_file_count_bin::0: 0
- trajectory_file_count_bin::1: 39
- trajectory_file_count_bin::2-3: 11
- trajectory_file_count_bin::4+: 0
- prediction_file_count_bin::0: 0
- prediction_file_count_bin::1: 20
- prediction_file_count_bin::2-3: 17
- prediction_file_count_bin::4+: 13

## Interpretation

This precise proxy can support claims about strict artifact availability per instance.
It cannot support claims such as exact number of repair iterations.

## Outputs

- `/home/user/llm_agent_reliability/outputs/22_q1_strengthening/a2_retrospective_budget_artifact_proxy_PRECISE.csv`
- `/home/user/llm_agent_reliability/outputs/22_q1_strengthening/a2_retrospective_budget_artifact_proxy_PRECISE_summary.csv`
- `/home/user/llm_agent_reliability/outputs/22_q1_strengthening/a2_retrospective_budget_artifact_proxy_PRECISE_debug_suspect_matches.csv`
