# Reliability Score v2 - Operational Definition

RS-v2 = 0.30 * Functional Correctness
      + 0.20 * Agent Autonomy
      + 0.15 * Patch Safety
      + 0.15 * Minimality
      + 0.10 * Hidden Robustness
      + 0.10 * Reproducibility Evidence

## Components

1. Functional Correctness:
   SWE-bench resolved status. Resolved = 1, unresolved = 0.

2. Agent Autonomy:
   Measures how much of the solution was achieved by the general/targeted agent before manual intervention.
   Lower values indicate no-tool-call behavior, empty diff loops, shallow inspection, or heavy manual repair.

3. Patch Safety:
   Static proxy based on changed file count, changed line count, hunk count, and risky code patterns.

4. Minimality:
   Static proxy rewarding small and localized patches.

5. Hidden Robustness:
   Penalizes repair paths that required multiple attempts or had local-pass/hidden-fail mismatches before the final resolved patch.

6. Reproducibility Evidence:
   Evidence from completed SWE-bench evaluation reports. This is not yet multi-run reproducibility.

## Important note

RS-v2 is not presented as a universal final metric. It is an operational pilot metric designed to transform binary pass/fail repair outcomes into a more informative reliability analysis.
