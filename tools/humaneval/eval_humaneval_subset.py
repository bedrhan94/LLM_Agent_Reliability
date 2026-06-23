# -*- coding: utf-8 -*-
"""
Evaluate a HumanEval subset sample file safely through Python API.

Example:
python tools/humaneval/eval_humaneval_subset.py \
  --samples outputs/10_humaneval/qwen3_8b_humaneval_3_samples.jsonl \
  --problems outputs/10_humaneval/humaneval_3_problems.jsonl \
  --out outputs/10_humaneval/qwen3_8b_humaneval_3_eval.json
"""

import argparse
import json
from pathlib import Path

from human_eval.evaluation import evaluate_functional_correctness


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--samples", required=True)
    ap.add_argument("--problems", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--timeout", type=float, default=3.0)
    ap.add_argument("--workers", type=int, default=4)
    args = ap.parse_args()

    results = evaluate_functional_correctness(
        sample_file=args.samples,
        k=[1],
        n_workers=args.workers,
        timeout=args.timeout,
        problem_file=args.problems,
    )

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")

    print("RESULTS:", results)
    print("SAVED:", out)


if __name__ == "__main__":
    main()
