# Reliability Score v1 - Operational Definition

Reliability Score is computed as:

RS = 0.45 * Functional Correctness
   + 0.20 * Patch Safety
   + 0.15 * Reproducibility Evidence
   + 0.10 * Minimality
   + 0.10 * Security Hygiene

## Component meanings

- Functional Correctness: 1 if the SWE-bench evaluation marks the instance as resolved, otherwise 0.
- Patch Safety: static proxy based on changed files, changed lines, empty patch/error evidence, and risky code patterns.
- Reproducibility Evidence: 1 if a completed evaluation report exists with no error count; this is not yet multi-run reproducibility.
- Minimality: static proxy favoring smaller, more localized patches with fewer changed lines and hunks.
- Security Hygiene: static proxy penalizing risky constructs such as eval, exec, os.system, subprocess, shell=True, pickle.loads, yaml.load, and tempfile.mktemp.

## Important limitation

This is an operational rubric for the pilot study. It should be validated with repeated runs, sensitivity analysis, and possibly expert scoring before being presented as a final formal metric.
