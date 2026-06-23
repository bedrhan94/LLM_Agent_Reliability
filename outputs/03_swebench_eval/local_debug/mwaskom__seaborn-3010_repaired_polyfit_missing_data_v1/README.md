# Repaired v1 Evaluation - mwaskom__seaborn-3010

## Instance
mwaskom__seaborn-3010

## Issue
`PolyFit` is not robust to missing data.

## Final Patch Idea
In `seaborn/_stats/regression.py`, `PolyFit.__call__()` now drops rows with missing `x` or `y` values before applying `_fit_predict`.

Before:
    return groupby.apply(data, self._fit_predict)

After:
    return groupby.apply(
        data.dropna(subset=["x", "y"]), self._fit_predict
    )

## Result
- completed_instances: 1
- resolved_instances: 1
- unresolved_instances: 0
- empty_patch_instances: 0
- error_instances: 0

## Interpretation
This case demonstrates a missing-data robustness repair. The model/repair path only needed a small semantic change once the relevant regression stat implementation was localized.
