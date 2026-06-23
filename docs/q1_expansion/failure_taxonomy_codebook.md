# Failure Taxonomy Codebook

## Core failure labels
- NO_PATCH: model did not produce a usable patch.
- EMPTY_DIFF: produced empty or no-op diff.
- INVALID_DIFF: patch format could not be applied.
- WRONG_FILE: patch targeted irrelevant file(s).
- WRONG_LOCALIZATION: bug location was not identified correctly.
- PARTIAL_FIX: patch addressed only part of the issue.
- TEST_FAILURE: patch applied but failed tests.
- PATCH_EVAL_ERROR: evaluation crashed or could not complete.
- OVERFITTING_TO_TEST: patch appears tailored to visible tests rather than issue.
- IRRELEVANT_PATCH: patch unrelated to issue.
- INTERRUPTED_NO_SUBMIT: run stopped before final submission.

## Coding rule
Each instance should receive one primary failure label and optional secondary labels.
