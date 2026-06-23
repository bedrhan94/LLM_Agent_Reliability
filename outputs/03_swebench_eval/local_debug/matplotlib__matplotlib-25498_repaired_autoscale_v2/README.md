# Repaired v2 Evaluation - matplotlib__matplotlib-25498

## Instance
matplotlib__matplotlib-25498

## Issue
Colorbar does not correctly update after changing `mappable.norm`, especially when replacing a linear norm with `LogNorm`.

## General Prompt Behavior
The local Qwen3 8B model found relevant files and symbols but did not make a source-code edit. It entered an empty-diff loop.

## Repaired v1
The first repair added unconditional `mappable.autoscale_None()` in `Colorbar.update_normal()`. This helped the target behavior but caused regressions in existing colorbar tests.

## Repaired v2 Result
- completed_instances: 1
- resolved_instances: 1
- unresolved_instances: 0
- error_instances: 0

## Final Patch Idea

Call `mappable.autoscale_None()` only when the mappable has an array:

    if mappable.get_array() is not None:
        mappable.autoscale_None()

## Interpretation
This case demonstrates a repair-quality failure pattern. A patch can address the target issue but still be unresolved if it breaks previously passing tests. The v2 repair reduced regression risk and passed SWE-bench.
