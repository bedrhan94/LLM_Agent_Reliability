from pathlib import Path
import csv
import json
import re
from datetime import datetime
from collections import Counter, defaultdict

ROOT = Path.cwd()
OUT = ROOT / "outputs"
DST = OUT / "22_q1_strengthening"
DST.mkdir(parents=True, exist_ok=True)

A2_CLEAN = OUT / "18_q1_costed_hitl" / "a2_costed_iteration_log_MERGED_50_VERIFIED_CLEAN_PATCH_PROVENANCE.csv"
MAIN_TABLE = OUT / "19_q1_final_tables" / "table_12_manuscript_main_a0_a1_a2_results.csv"

proxy_csv = DST / "a2_retrospective_budget_artifact_proxy.csv"
summary_csv = DST / "a2_retrospective_budget_artifact_proxy_summary.csv"
report_md = DST / "a2_retrospective_budget_artifact_proxy_report.md"

def read_csv(path):
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8", errors="replace", newline="") as f:
        return list(csv.DictReader(f))

rows = read_csv(A2_CLEAN)
if not rows:
    raise FileNotFoundError(f"Could not read A2 clean table: {A2_CLEAN}")

headers = list(rows[0].keys())

def pick_col(candidates):
    lower = {h.lower(): h for h in headers}
    for c in candidates:
        if c.lower() in lower:
            return lower[c.lower()]
    for h in headers:
        hl = h.lower()
        for c in candidates:
            if c.lower() in hl:
                return h
    return None

instance_col = pick_col(["instance_id", "swebench_instance_id", "task_id", "instance", "id"])
repo_col = pick_col(["repo", "repository", "repo_name"])
prov_col = pick_col(["a2_provenance", "provenance", "provenance_block", "source_block"])
patch_status_col = pick_col(["patch_provenance_status", "patch_status", "a2_patch_provenance_status"])
resolved_col = pick_col(["resolved", "is_resolved", "a2_resolved", "verified_resolved"])

if instance_col is None:
    raise RuntimeError(f"Could not infer instance_id column. Headers: {headers}")

def normalize_id(x):
    x = str(x or "").strip()
    return x

def search_terms(instance_id):
    iid = normalize_id(instance_id)
    terms = {iid}
    terms.add(iid.replace("__", "/"))
    terms.add(iid.replace("__", "_"))
    terms.add(iid.replace("/", "__"))
    terms.add(iid.replace("/", "_"))
    terms.add(iid.replace("-", "_"))
    terms.add(iid.replace("_", "-"))
    # last parts are useful for files named by issue number
    for part in re.split(r"[/_\-]+", iid):
        if len(part) >= 4:
            terms.add(part)
    return [t for t in terms if t]

# Collect all candidate files once
search_roots = [
    OUT / "09_final_pilot_lock",
    OUT / "12_swebench_expanded",
    OUT / "13_human_prompt_ablation",
    OUT / "18_q1_costed_hitl",
    OUT / "19_q1_final_tables",
]

all_files = []
for sr in search_roots:
    if sr.exists():
        for p in sr.rglob("*"):
            if p.is_file():
                all_files.append(p)

def classify_file(p):
    name = p.name.lower()
    suffix = p.suffix.lower()

    if suffix in [".patch", ".diff"]:
        return "patch_or_diff"
    if suffix == ".json":
        if "eval" in name or "report" in name or "result" in name:
            return "eval_json"
        if "traj" in name or "trajectory" in name:
            return "trajectory_json"
        if "status" in name:
            return "status_json"
        return "json_other"
    if suffix == ".jsonl":
        if "traj" in name or "trajectory" in name:
            return "trajectory_jsonl"
        if "prediction" in name or "pred" in name:
            return "prediction_jsonl"
        return "jsonl_other"
    if suffix in [".log", ".txt", ".md"]:
        if "eval" in name or "report" in name or "result" in name:
            return "eval_text"
        if "traj" in name or "trajectory" in name:
            return "trajectory_text"
        if "status" in name:
            return "status_text"
        return "text_log_md"
    if suffix == ".csv":
        return "csv"
    return "other"

def safe_rel(p):
    try:
        return str(p.relative_to(ROOT))
    except Exception:
        return str(p)

out_rows = []

for r in rows:
    iid = normalize_id(r.get(instance_col, ""))
    terms = search_terms(iid)

    matched = []
    for p in all_files:
        s = safe_rel(p).lower()
        if any(t.lower() in s for t in terms):
            matched.append(p)

    class_counts = Counter(classify_file(p) for p in matched)

    patch_files = [p for p in matched if classify_file(p) == "patch_or_diff"]
    eval_files = [p for p in matched if classify_file(p) in ["eval_json", "eval_text", "status_json", "status_text"]]
    traj_files = [p for p in matched if "trajectory" in classify_file(p) or "traj" in classify_file(p)]
    pred_files = [p for p in matched if "prediction" in classify_file(p)]

    mtimes = []
    for p in matched:
        try:
            mtimes.append(p.stat().st_mtime)
        except Exception:
            pass

    if mtimes:
        first_time = datetime.fromtimestamp(min(mtimes)).isoformat(timespec="seconds")
        last_time = datetime.fromtimestamp(max(mtimes)).isoformat(timespec="seconds")
        span_minutes = round((max(mtimes) - min(mtimes)) / 60.0, 2)
    else:
        first_time = ""
        last_time = ""
        span_minutes = ""

    # Important: this is NOT iteration count. It is only artifact count proxy.
    artifact_proxy_attempt_signal = max(len(patch_files), len(eval_files), len(traj_files), len(pred_files))

    if len(patch_files) > 0 and len(eval_files) > 0:
        evidence_level = "patch_plus_eval_artifacts_found"
    elif len(patch_files) > 0:
        evidence_level = "patch_artifacts_found"
    elif len(eval_files) > 0:
        evidence_level = "eval_or_status_artifacts_found"
    elif matched:
        evidence_level = "weak_artifact_name_match_only"
    else:
        evidence_level = "no_matching_artifacts_found_by_filename_scan"

    out_rows.append({
        "instance_id": iid,
        "repository": r.get(repo_col, "") if repo_col else "",
        "resolved": r.get(resolved_col, "") if resolved_col else "",
        "provenance_block": r.get(prov_col, "") if prov_col else "",
        "patch_provenance_status": r.get(patch_status_col, "") if patch_status_col else "",
        "matched_artifact_count": len(matched),
        "patch_or_diff_file_count": len(patch_files),
        "eval_or_status_file_count": len(eval_files),
        "trajectory_file_count": len(traj_files),
        "prediction_file_count": len(pred_files),
        "artifact_proxy_attempt_signal": artifact_proxy_attempt_signal,
        "artifact_proxy_is_exact_iteration_count": "NO",
        "first_artifact_mtime": first_time,
        "last_artifact_mtime": last_time,
        "artifact_mtime_span_minutes_proxy": span_minutes,
        "evidence_level_from_filename_scan": evidence_level,
        "example_matched_files": " | ".join(safe_rel(p) for p in matched[:8]),
        "methodological_note": "Counts are retrospective artifact proxies only. They are not human-time, token cost, or exact iteration counts."
    })

fieldnames = list(out_rows[0].keys())
with proxy_csv.open("w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=fieldnames)
    w.writeheader()
    w.writerows(out_rows)

# Summary
summary = []
summary.append({"metric": "total_a2_rows", "value": len(out_rows)})
summary.append({"metric": "rows_with_any_filename_matched_artifact", "value": sum(1 for x in out_rows if int(x["matched_artifact_count"]) > 0)})
summary.append({"metric": "rows_with_patch_or_diff_files", "value": sum(1 for x in out_rows if int(x["patch_or_diff_file_count"]) > 0)})
summary.append({"metric": "rows_with_eval_or_status_files", "value": sum(1 for x in out_rows if int(x["eval_or_status_file_count"]) > 0)})
summary.append({"metric": "rows_with_trajectory_files", "value": sum(1 for x in out_rows if int(x["trajectory_file_count"]) > 0)})
summary.append({"metric": "rows_with_no_matching_artifacts_by_filename", "value": sum(1 for x in out_rows if x["evidence_level_from_filename_scan"] == "no_matching_artifacts_found_by_filename_scan")})

by_evidence = Counter(x["evidence_level_from_filename_scan"] for x in out_rows)
for k, v in by_evidence.items():
    summary.append({"metric": f"evidence_level::{k}", "value": v})

patch_count_bins = Counter()
for x in out_rows:
    c = int(x["patch_or_diff_file_count"])
    if c == 0:
        b = "0"
    elif c == 1:
        b = "1"
    elif c <= 3:
        b = "2-3"
    else:
        b = "4+"
    patch_count_bins[b] += 1

for k in ["0", "1", "2-3", "4+"]:
    summary.append({"metric": f"patch_or_diff_count_bin::{k}", "value": patch_count_bins[k]})

with summary_csv.open("w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["metric", "value"])
    w.writeheader()
    w.writerows(summary)

# Markdown report
lines = []
lines.append("# A2 Retrospective Budget Artifact Proxy Report")
lines.append("")
lines.append(f"Generated: {datetime.now().isoformat(timespec='seconds')}")
lines.append("")
lines.append("## Purpose")
lines.append("")
lines.append("This report tries to strengthen the reviewer-facing A2 analysis without fabricating missing budget data.")
lines.append("It scans existing retrospective artifacts and extracts artifact-count proxies per A2 instance.")
lines.append("")
lines.append("## Critical boundary")
lines.append("")
lines.append("- These are not exact iteration counts.")
lines.append("- These are not human-time measurements.")
lines.append("- These are not token/cost measurements.")
lines.append("- They are filename/path-based retrospective artifact proxies.")
lines.append("- Exact A2 budget analysis still requires a prospective logged re-run.")
lines.append("")
lines.append("## Summary")
lines.append("")
for row in summary:
    lines.append(f"- {row['metric']}: {row['value']}")
lines.append("")
lines.append("## Interpretation")
lines.append("")
lines.append("The proxy table can support claims about artifact availability and patch/evaluation evidence density.")
lines.append("It cannot support claims such as 'instance X required exactly N iterations' unless independently verified from full attempt logs.")
lines.append("")
lines.append("## Outputs")
lines.append("")
lines.append(f"- `{proxy_csv}`")
lines.append(f"- `{summary_csv}`")

report_md.write_text("\n".join(lines) + "\n", encoding="utf-8")

print("DONE")
print("Proxy CSV:", proxy_csv)
print("Summary CSV:", summary_csv)
print("Report:", report_md)
print("Rows:", len(out_rows))
