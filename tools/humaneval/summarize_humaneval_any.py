# -*- coding: utf-8 -*-
import argparse
import json
import pandas as pd
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--samples", required=True)
ap.add_argument("--generations", required=True)
ap.add_argument("--eval", required=True)
ap.add_argument("--out-prefix", required=True)
args = ap.parse_args()

sample_results = Path(args.samples + "_results.jsonl")
gen_path = Path(args.generations)
eval_path = Path(args.eval)
out_prefix = Path(args.out_prefix)

assert sample_results.exists(), f"Missing results jsonl: {sample_results}"
assert gen_path.exists(), f"Missing generations csv: {gen_path}"
assert eval_path.exists(), f"Missing eval json: {eval_path}"

rows = []
for line in sample_results.read_text(encoding="utf-8").splitlines():
    if line.strip():
        rows.append(json.loads(line))

df_res = pd.DataFrame(rows)
df_gen = pd.read_csv(gen_path)
df = df_gen.merge(df_res, on="task_id", how="left", suffixes=("_gen", "_eval"))

eval_data = json.loads(eval_path.read_text(encoding="utf-8"))

summary = {
    "model": df_gen["model"].iloc[0] if "model" in df_gen.columns and len(df_gen) else "",
    "benchmark": "HumanEval",
    "task_count": int(len(df)),
    "passed_count": int(df["passed"].sum()) if "passed" in df.columns else None,
    "failed_count": int((~df["passed"]).sum()) if "passed" in df.columns else None,
    "pass_at_1": float(eval_data["pass@1"]),
    "avg_elapsed_sec": float(df["elapsed_sec"].mean()) if "elapsed_sec" in df.columns else None,
}

detail_path = Path(str(out_prefix) + "_detailed_results.csv")
failed_path = Path(str(out_prefix) + "_failed_tasks.csv")
summary_path = Path(str(out_prefix) + "_summary.csv")

df.to_csv(detail_path, index=False, encoding="utf-8")
pd.DataFrame([summary]).to_csv(summary_path, index=False, encoding="utf-8")

if "passed" in df.columns:
    failed = df[df["passed"] == False].copy()
else:
    failed = pd.DataFrame()
failed.to_csv(failed_path, index=False, encoding="utf-8")

print("SUMMARY:")
for k, v in summary.items():
    print(f"{k}: {v}")

print("\nFAILED TASKS:")
if len(failed):
    cols = [c for c in ["task_id", "elapsed_sec", "raw_response", "completion", "result"] if c in failed.columns]
    print(failed[cols].to_string(index=False, max_colwidth=250))
else:
    print("No failed tasks.")
