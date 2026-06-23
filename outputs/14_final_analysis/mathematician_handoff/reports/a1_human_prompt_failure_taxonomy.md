# A1 Human-Prompt Failure Taxonomy

Generated: 2026-06-07 15:34:29

Total instances: **50**

## Outcome Counts

| outcome_type | count | percentage | interpretation |
|---|---:|---:|---|
| no_patch | 37 | 74.00% | Agent produced no non-empty patch/prediction; often no-tool-call or empty-diff behavior. |
| unresolved | 11 | 22.00% | Agent produced a patch, but SWE-bench evaluation remained unresolved. |
| resolved | 1 | 2.00% | Patch passed SWE-bench evaluation. |
| patch_eval_error | 1 | 2.00% | Patch/prediction could not be evaluated successfully due to patch/evaluation error. |

## Interpretation

The dominant failure mode in the human-prompt single-shot condition is no-patch/no-prediction behavior. This indicates that the model frequently failed before producing a candidate repair, even when given a structured human-engineered prompt. A smaller subset produced patches that did not resolve the target tests. Therefore, the primary limitation is not only patch correctness but also reliable transition from issue understanding to concrete source-code modification.