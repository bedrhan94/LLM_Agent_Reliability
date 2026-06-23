# -*- coding: utf-8 -*-
"""Summarize qwen2.5-coder:7b multimodel run results."""
import json
from pathlib import Path
import pandas as pd

MODEL_TAG = "qwen25coder_7b_human_prompt_v3"
MANIFEST = Path("outputs/13_human_prompt_ablation/tables/human_prompt_50_instance_manifest.csv")
RUN_DIR = Path("outputs/16_q1_multimodel_runs/qwen25coder_7b/runs")
REPORT_DIR = Path("outputs/16_q1_multimodel_runs/qwen25coder_7b/reports")
OUT_DIR = Path("outputs/16_q1_multimodel_runs/qwen25coder_7b/tables")
OUT_DIR.mkdir(parents=True, exist_ok=True)

manifest = pd.read_csv(MANIFEST, dtype=str).fillna("")


def read_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None


def md_escape(x):
    return str(x).replace("|", "\\|").replace("\n", " ")


def simple_markdown_table(df):
    if df.empty:
        return "_No rows._"
    cols = list(df.columns)
    lines = ["| " + " | ".join(cols) + " |", "| " + " | ".join(["---"] * len(cols)) + " |"]
    for _, row in df.iterrows():
        lines.append("| " + " | ".join(md_escape(str(row[c])) for c in cols) + " |")
    return "\n".join(lines)


def find_eval_result(instance_id):
    d = REPORT_DIR / instance_id
    if not d.exists():
        return {"eval_status": "not_evaluated", "resolved": False, "report_path": ""}
    reports = sorted(d.glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True)
    if not reports:
        reports = sorted(d.rglob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True)
    if not reports:
        return {"eval_status": "not_evaluated", "resolved": False, "report_path": ""}
    p = reports[0]
    data = read_json(p)
    if not isinstance(data, dict):
        return {"eval_status": "bad_report_json", "resolved": False, "report_path": str(p)}
    if "resolved_instances" in data:
        resolved = int(data.get("resolved_instances", 0)) == 1
        errors = int(data.get("error_instances", 0)) > 0
        unresolved = int(data.get("unresolved_instances", 0)) == 1
        if errors:
            status = "eval_error"
        elif resolved:
            status = "resolved"
        elif unresolved:
            status = "unresolved"
        else:
            status = "not_completed"
        return {"eval_status": status, "resolved": resolved, "report_path": str(p)}
    if instance_id in data and isinstance(data[instance_id], dict):
        resolved = bool(data[instance_id].get("resolved", False))
        return {"eval_status": "resolved" if resolved else "unresolved", "resolved": resolved, "report_path": str(p)}
    return {"eval_status": "unknown_report_schema", "resolved": False, "report_path": str(p)}


rows = []
for _, row in manifest.iterrows():
    iid = row["instance_id"]
    safe_id = iid.replace("/", "_").replace(":", "_")
    analysis_path = RUN_DIR / "meta" / f"{safe_id}.{MODEL_TAG}.analysis.json"
    analysis = read_json(analysis_path) if analysis_path.exists() else {}

    has_run = bool(analysis)
    has_patch = bool(analysis.get("has_patch", False)) if analysis else False
    patch_lines = int(analysis.get("patch_line_count", 0) or 0) if analysis else 0
    complete = bool(analysis.get("has_complete_marker", False)) if analysis else False
    pred_path_str = analysis.get("prediction_path", "") if analysis else ""
    pred_nonempty = Path(pred_path_str).exists() and Path(pred_path_str).stat().st_size > 0 if pred_path_str else False

    ev = find_eval_result(iid) if pred_nonempty else {
        "eval_status": "no_prediction" if has_run else "not_run",
        "resolved": False,
        "report_path": "",
    }

    if ev["resolved"]:
        outcome = "resolved"
    elif not has_run:
        outcome = "not_run"
    elif not has_patch:
        outcome = "no_patch"
    elif ev["eval_status"] == "eval_error":
        outcome = "patch_eval_error"
    else:
        outcome = ev["eval_status"]

    rows.append({
        "instance_id": iid,
        "repo": row.get("repo", ""),
        "model_tag": MODEL_TAG,
        "has_run": has_run,
        "has_patch": has_patch,
        "patch_line_count": patch_lines,
        "has_complete_marker": complete,
        "prediction_nonempty": pred_nonempty,
        "eval_status": ev["eval_status"],
        "resolved": ev["resolved"],
        "outcome": outcome,
        "report_path": ev["report_path"],
    })

df = pd.DataFrame(rows)

out_csv = OUT_DIR / "qwen25coder_7b_results_summary.csv"
out_md = OUT_DIR / "qwen25coder_7b_results_summary.md"

df.to_csv(out_csv, index=False, encoding="utf-8")

outcome_df = df["outcome"].value_counts(dropna=False).reset_index()
outcome_df.columns = ["outcome", "count"]
run_cols = ["instance_id", "repo", "has_patch", "patch_line_count", "eval_status", "resolved", "outcome"]
run_df = df[df["has_run"]].copy()[run_cols]

lines = [
    "# qwen2.5-coder:7b Results Summary",
    "",
    f"Total: {len(df)}",
    f"Run completed: {int(df['has_run'].sum())}/{len(df)}",
    f"Resolved: {int(df['resolved'].sum())}/{len(df)}",
    "",
    "## Outcome counts",
    "",
    simple_markdown_table(outcome_df),
    "",
    "## Run rows",
    "",
    simple_markdown_table(run_df),
]
out_md.write_text("\n".join(lines), encoding="utf-8")

print("QWEN25CODER_SUMMARY_CREATED")
print("CSV:", out_csv)
print("MD :", out_md)
print()
print("OVERALL:")
print(df["outcome"].value_counts(dropna=False).to_string())
print()
print(f"RUN_COMPLETED: {int(df['has_run'].sum())} / {len(df)}")
print(f"RESOLVED: {int(df['resolved'].sum())} / {len(df)}")
