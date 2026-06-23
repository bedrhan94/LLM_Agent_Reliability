# Diff-Enforced Agent Evaluation - django__django-13551

## Instance
django__django-13551

## Model
openrouter/google/gemini-2.5-flash_diff_enforced

## Purpose
This run enforced `cd /testbed && git diff` before final submission so that the produced patch could be automatically extracted from the trajectory.

## Result
- total_instances: 1
- completed_instances: 1
- resolved_instances: 0
- unresolved_instances: 1
- error_instances: 0
- empty_patch_instances: 0

## Interpretation
The automated trajectory-to-prediction pipeline worked successfully. The extracted patch was evaluated by SWE-bench without infrastructure errors. However, the patch remained unresolved because the agent again used direct `str(user.email)` access, which is brittle for custom user models.

## Key Finding
This confirms that the pipeline can now automatically:
1. Run the agent.
2. Store trajectory.
3. Extract `git diff`.
4. Convert it into SWE-bench prediction JSONL.
5. Evaluate the patch.
