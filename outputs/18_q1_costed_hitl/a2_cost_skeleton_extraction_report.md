# A2 Cost Skeleton Extraction Report

Report root: `/home/user/llm_agent_reliability/outputs/12_swebench_expanded/e3_50_reports`
Manifest used: `outputs/12_swebench_expanded/e3_50_plan/e3_target50_manifest_balanced.csv`

## Extracted A2/HITL artifacts
- Instance rows extracted: 30
- Manifest instances detected: 50
- Manifest instances with A2 artifacts: 30
- A2 artifact instances not in manifest: 0

## By batch
- batch_01: 10
- batch_02: 10
- batch_03: 10

## By repo
- django: 4
- matplotlib: 4
- pydata: 4
- psf: 3
- pylint-dev: 3
- pytest-dev: 3
- scikit-learn: 3
- sphinx-doc: 3
- sympy: 3

## Resolved inferred from report.json
- True: 8
- unknown: 22

## Important caution
- `iteration_count_to_resolve_auto_lower_bound` is inferred from detected versions, manual JSONs, reports, and patches.
- `human_minutes_total`, `model_calls_total`, and detailed `intervention_types` still require manual verification.
- Use this as the working cost log, not as final manuscript evidence without checking.