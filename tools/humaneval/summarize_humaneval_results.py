# -*- coding: utf-8 -*-
import json
import pandas as pd
from pathlib import Path

base = Path("outputs/10_humaneval")

result_path = base / "qwen3_8b_humaneval_20_samples.jsonl_results.jsonl"
generation_path = base / "qwen3_8b_humaneval_20_generations.csv"
eval_path = base / "qwen3_8b_humaneval_20_eval.json"

assert result_path.exists(), f"Missing: {result_path}"
assert generation_path.exists(), f"Missing: {generation_path}"
assert eval_path.exists(), f"Missing: {eval_path}"

rows = []
for line in result_path.read_text(encoding="utf-8").splitlines():
    if line.strip():
        rows.append(json.loads(line))

df_res = pd.DataFrame(rows)
df_gen = pd.read_csv(generation_path)

# result jsonl genelde task_id ve passed içerir; varsa diğer kolonları da korur
df = df_gen.merge(df_res, on="task_id", how="left", suffixes=("_gen", "_eval"))

summary = {
    "benchmark": "HumanEval",
    "model": "qwen3:8b",
    "task_count": int(len(df)),
    "passed_count": int(df["passed"].sum()) if "passed" in df.columns else None,
    "failed_count": int((~df["passed"]).sum()) if "passed" in df.columns else None,
    "pass_at_1": float(json.loads(eval_path.read_text(encoding="utf-8"))["pass@1"]),
    "avg_elapsed_sec": float(df["elapsed_sec"].mean()),
}

out_detail = base / "qwen3_8b_humaneval_20_detailed_results.csv"
out_failed = base / "qwen3_8b_humaneval_20_failed_tasks.csv"
out_summary = base / "qwen3_8b_humaneval_20_summary.csv"

df.to_csv(out_detail, index=False, encoding="utf-8")

if "passed" in df.columns:
    df_failed = df[df["passed"] == False].copy()
else:
    df_failed = pd.DataFrame()

df_failed.to_csv(out_failed, index=False, encoding="utf-8")
pd.DataFrame([summary]).to_csv(out_summary, index=False, encoding="utf-8")

print("SUMMARY:")
for k, v in summary.items():
    print(f"{k}: {v}")

print("\nSAVED:")
print(out_summary)
print(out_detail)
print(out_failed)

print("\nFAILED TASKS:")
if len(df_failed):
    cols = [c for c in ["task_id", "elapsed_sec", "raw_response", "completion", "result"] if c in df_failed.columns]
    print(df_failed[cols].to_string(index=False, max_colwidth=300))
else:
    print("No failed tasks found or passed column unavailable.")
