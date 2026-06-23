# Q1 Expansion Gap Report

## Existing artifact status
- a0_a1_a2_final_comparison: exists=True path=`outputs/14_final_analysis/tables/a0_a1_a2_final_comparison.csv`
- a0_a1_a2_report: exists=True path=`outputs/14_final_analysis/reports/a0_a1_a2_final_comparison.md`
- pilot20_summary: exists=True path=`outputs/09_final_pilot_lock/_final_summary/pilot20_unique_resolved_summary.csv`
- batch01_status: exists=True path=`outputs/12_swebench_expanded/e3_50_reports/batch_01/final_lock/batch_01_final_status.csv`
- batch01_summary: exists=True path=`outputs/12_swebench_expanded/e3_50_reports/batch_01/final_lock/batch_01_final_summary.json`
- e3_target50_manifest: exists=True path=`outputs/12_swebench_expanded/e3_50_plan/e3_target50_manifest.csv`
- e3_target50_manifest_balanced: exists=True path=`outputs/12_swebench_expanded/e3_50_plan/e3_target50_manifest_balanced.csv`

## Existing protocol summary
- : completed=10, resolved=0, success_rate=0.0, patch_produced_count=2
- : completed=50, resolved=1, success_rate=0.02, patch_produced_count=13
- : completed=50, resolved=50, success_rate=1.0, patch_produced_count=50

## Manual repair coverage
- Manual JSON artifacts detected: 54
- Unique manual instance folders detected: 29
- batch_01: 16 manual JSON artifacts
- batch_01_manual_progress_after_django10924.json: 1 manual JSON artifacts
- batch_01_manual_progress_after_matplotlib18869.json: 1 manual JSON artifacts
- batch_01_manual_progress_after_pylint5859.json: 1 manual JSON artifacts
- batch_01_manual_progress_after_pytest11143.json: 1 manual JSON artifacts
- batch_01_manual_progress_after_sklearn10297.json: 1 manual JSON artifacts
- batch_01_manual_progress_after_sphinx10325.json: 1 manual JSON artifacts
- batch_01_manual_progress_after_sympy11400.json: 1 manual JSON artifacts
- batch_01_manual_progress_after_xarray3364.json: 1 manual JSON artifacts
- batch_01_manual_progress_complete.json: 1 manual JSON artifacts
- batch_02: 10 manual JSON artifacts
- batch_02_manual_progress_after_django11001.json: 1 manual JSON artifacts
- batch_02_manual_progress_after_matplotlib22711.json: 1 manual JSON artifacts
- batch_02_manual_progress_after_pylint6506.json: 1 manual JSON artifacts
- batch_02_manual_progress_after_pytest11148.json: 1 manual JSON artifacts
- batch_02_manual_progress_after_requests3362.json: 1 manual JSON artifacts
- batch_02_manual_progress_after_sklearn10508.json: 1 manual JSON artifacts
- batch_02_manual_progress_after_sphinx10451.json: 1 manual JSON artifacts
- batch_02_manual_progress_after_sympy11870.json: 1 manual JSON artifacts
- batch_02_manual_progress_after_xarray4094.json: 1 manual JSON artifacts
- batch_03: 10 manual JSON artifacts

## Patch inventory
- Total patch/diff artifacts under outputs/12_swebench_expanded: 104
- Manual patch artifacts: 77
- General/other patch artifacts: 27

## Q1-critical missing items to complete
- A0 must either be completed on the same 50 instances or moved out of the main comparison.
- A2 needs an instance-level cost log: human minutes, iterations, model calls, test runs, and intervention types.
- A1 must be repeated with at least one second model, preferably qwen2.5-coder:7b.
- A scaffolded Agentless-style localization-repair-validation baseline should be added.
- Failure taxonomy should be coded per instance, ideally with a second coder/agreement check.
- Final manuscript should frame the work as cost-aware reliability evaluation, not as an autonomous SOTA repair agent.