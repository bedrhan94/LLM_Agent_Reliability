# Repaired v3 Evaluation - astropy__astropy-7746

## Instance
astropy__astropy-7746

## Issue
Passing empty lists or arrays to WCS transformations raised InconsistentAxisTypesError instead of returning empty outputs.

## General Prompt Behavior
The local Qwen3 8B general prompt found astropy/wcs/wcs.py but repeatedly produced empty git diffs without editing the source.

## Repair Attempts
- v1: Did not apply because the searched code block did not exactly match the actual source.
- v2: Passed local smoke and WCS tests, but SWE-bench remained unresolved.
- v3: Returned early before broadcast when an input axis is empty and handled empty single-array forms. SWE-bench passed.

## Repaired v3 Result
- completed_instances: 1
- resolved_instances: 1
- unresolved_instances: 0
- empty_patch_instances: 0
- error_instances: 0

## Final Patch Idea
In astropy/wcs/wcs.py, _array_converter avoids calling wcslib for zero-size inputs and directly returns empty outputs with compatible shapes.

## Interpretation
This case demonstrates hidden-shape expectation sensitivity: local tests were not enough until both list-of-arrays and single-array empty input forms were handled before the native WCS call.
