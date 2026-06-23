# Repaired v3 Evaluation - astropy__astropy-14995

## Instance
astropy__astropy-14995

## Issue
`NDDataRef` mask propagation fails when one operand does not have a mask, especially with `handle_mask=np.bitwise_or`.

## General Prompt Behavior
The local Qwen3 8B model inspected `astropy/nddata/nddata.py`, but then drifted into repository-level files such as `setup.py` and `setup.cfg`. It did not locate or edit the arithmetic mask propagation logic in `astropy/nddata/mixins/ndarithmetic.py`.

## Repaired v1
The first repair attempt resulted in an empty patch being submitted to SWE-bench.

## Repaired v2
The second repair produced a non-empty patch but introduced an indentation error. The test suite failed during collection before evaluating the actual target behavior.

## Repaired v3 Result
- completed_instances: 1
- resolved_instances: 1
- unresolved_instances: 0
- empty_patch_instances: 0
- error_instances: 0

## Final Patch Idea
In `_arithmetic_mask()`, when only one operand has a mask, return a deep copy of the existing mask instead of passing `None` into callables such as `np.bitwise_or`.

## Interpretation
This case demonstrates wrong-focus agent behavior, empty-patch failure, edit-format failure, and finally a successful semantic repair. The correct repair is small, but only after localizing the bug to the arithmetic mask propagation method.
