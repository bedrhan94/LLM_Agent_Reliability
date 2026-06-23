# Repaired v2 Evaluation - mwaskom__seaborn-2848

## Instance
mwaskom__seaborn-2848

## Issue
`pairplot` and related hue-mapped plots fail when `hue_order` does not contain all values present in the hue column.

## General Prompt Behavior
The local Qwen3 8B general prompt initially failed to produce structured tool calls. After repeated warnings, it performed limited repository inspection but did not produce a patch.

## Repaired v1
The first repair filtered `PairGrid` data according to `hue_order`. This was wrong localization because the SWE-bench target failure occurred in `scatterplot` hue mapping, not only in `PairGrid`.

## Repaired v2 Result
- completed_instances: 1
- resolved_instances: 1
- unresolved_instances: 0
- empty_patch_instances: 0
- error_instances: 0

## Final Patch Idea
In `HueMapping._lookup_single()`, when a categorical hue value is not present in the lookup table because it was excluded by `hue_order`, return a transparent color instead of calling `norm` or `np.isnan` on a string category.

## Interpretation
This case demonstrates wrong localization followed by successful shared-layer repair. The reported symptom involved `pairplot`, but the tested failure was in the common hue-mapping layer used by relational plots.
