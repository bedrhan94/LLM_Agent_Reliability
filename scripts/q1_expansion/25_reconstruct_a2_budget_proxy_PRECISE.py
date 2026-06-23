from pathlib import Path
import csv
import re
from datetime import datetime
from collections import Counter

ROOT = Path.cwd()
OUT = ROOT / "outputs"
DST = OUT / "22_q1_strengthening"
DST.mkdir(parents=True, exist_ok=True)

A2_CLEAN = OUT / "18_q1_costed_hitl" / "a2_costed_iteration_log_MERGED_50_VERIFIED_CLEAN_PATCH_PROVENANCE.csv"

proxy_csv = DST / "a2_retrospective_budget_artifact_proxy_PRECISE.csv"
summary_csv = DST / "a2_retrospective_budget_artifact_proxy_PRECISE_summary.csv"
report_md = DST / "a2_retrospective_budget_artifact_proxy_PRECISE_report.md"
debug_csv = DST / "a2_retrospective_budget_artifact_proxy_PRECISE_debug_suspect_matches.csv"

def read_csv(path):
    with path.open("r", encoding="utf-8", errors="replace", newline="") as f:
        return list(csv.DictReader(f))

rows = read_csv(A2_CLEAN)
if not rows:
    raise FileNotFoundError(A2_CLEAN)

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
    raise RuntimeError(f"Could not infer instance column. Headers={headers}")

def norm_path(s):
    return str(s).replace("\\", "/").lower()

def instance_variants(instance_id):
    """
    Strict variants only.
    DO NOT include repo-only tokens like 'astropy' because that creates false matches.
    """
    iid = str(instance_id or "").strip()
    variants = set()
    variants.add(iid)
    variants.add(iid.replace("/", "__"))
    variants.add(iid.replace("/", "_"))
    variants.add(iid.replace("__", "/"))
    variants.add(iid.replace("__", "_"))
    variants.add(iid.replace("-", "_"))
    variants.add(iid.replace("_", "-"))

    # Common SWE-bench pattern: org__repo-12345
    # Add repo-issue and org__repo-issue variants, but never org/repo alone.
    m = re.match(r"^(.+?)__(.+?)-(\d+)$", iid)
    if m:
        org, repo, num = m.groups()
        variants.add(f"{org}__{repo}-{num}")
        variants.add(f"{org}/{repo}-{num}")
        variants.add(f"{org}_{repo}_{num}")
        variants.add(f"{repo}-{num}")
        variants.add(f"{repo}_{num}")

    return sorted({v.lower() for v in variants if v and len(v) >= 6}, key=len, reverse=True)

def path_matches_instance(path, instance_id):
    s = norm_path(path)
    variants = instance_variants(instance_id)

    for v in variants:
        v = v.lower()
        # Boundary-ish check: variant should appear as a meaningful filename/path token
        # Allow punctuation around it, but don't match short generic strings.
        if v in s:
            return True
    return False

search_roots = [
    OUT / "09_final_pilot_lock",
    OUT / "12_swebench_expanded",
    OUT / "13_human_prompt_ablation",
    OUT / "18_q1_costed_hitl",
    OUT / "19_q1_final_tables",
]

all_files = []
for root in search_roots:
    if root.exists():
        all_files.extend([p for p in root.rglob("*") if p.is_file()])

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

# For suspect detection: if a matched file path contains another known instance id
all_instance_ids = [str(r.get(instance_col, "")).strip() for r in rows]
all_instance_ids = [x for x in all_instance_ids if x]

out_rows = []
suspects = []

for r in rows:
    iid = str(r.get(instance_col, "")).strip()

    matched = []
    for p in all_files:
        rel = safe_rel(p)
        if path_matches_instance(rel, iid):
            matched.append(p)

    patch_files = [p for p in matched if classify_file(p) == "patch_or_diff"]
    eval_files = [p for p in matched if classify_file(p) in ["eval_json", "eval_text", "status_json", "status_text"]]
    traj_files = [p for p in matched if "traj" in classify_file(p) or "trajectory" in classify_file(p)]
    pred_files = [p for p in matched if "prediction" in classify_file(p)]

    # Suspect cross-instance contamination check
    for p in matched:
        rel_lower = norm_path(safe_rel(p))
        other_hits = []
        for other in all_instance_ids:
            if other == iid:
                continue
            for v in instance_variants(other):
                if v in rel_lower:
                    other_hits.append(other)
                    break
        if other_hits:
            suspects.append({
                "current_instance_id": iid,
                "matched_file": safe_rel(p),
                "also_matches_other_instance_ids": "|".join(sorted(set(other_hits))[:10])
            })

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

    artifact_proxy_attempt_signal = max(len(patch_files), len(eval_files), len(traj_files), len(pred_files))

    if patch_files and eval_files:
        evidence = "patch_plus_eval_artifacts_found"
    elif patch_files:
        evidence = "patch_artifacts_found"
    elif eval_files:
        evidence = "eval_or_status_artifacts_found"
    elif matched:
        evidence = "weak_precise_name_match_only"
    else:
        evidence = "no_precise_matching_artifacts_found"

    out_rows.append({
        "instance_id": iid,
        "repository": r.get(repo_col, "") if repo_col else "",
        "resolved": r.get(resolved_col, "") if resolved_col else "",
        "provenance_block": r.get(prov_col, "") if prov_col else "",
        "patch_provenance_status": r.get(patch_status_col, "") if patch_status_col else "",
        "strict_variants_used": " | ".join(instance_variants(iid)),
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
        "evidence_level_from_precise_filename_scan": evidence,
        "example_matched_files": " | ".join(safe_rel(p) for p in matched[:8]),
        "methodological_note": "Strict filename/path matches only. Counts are artifact proxies, not exact iterations, human-time, or token cost."
    })

fieldnames = list(out_rows[0].keys())
with proxy_csv.open("w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=fieldnames)
    w.writeheader()
    w.writerows(out_rows)

if suspects:
    with debug_csv.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["current_instance_id", "matched_file", "also_matches_other_instance_ids"])
        w.writeheader()
        w.writerows(suspects)
else:
    with debug_csv.open("w", encoding="utf-8", newline="") as f:
        f.write("current_instance_id,matched_file,also_matches_other_instance_ids\n")

summary = []
summary.append({"metric": "total_a2_rows", "value": len(out_rows)})
summary.append({"metric": "rows_with_any_precise_matched_artifact", "value": sum(int(x["matched_artifact_count"]) > 0 for x in out_rows)})
summary.append({"metric": "rows_with_patch_or_diff_files", "value": sum(int(x["patch_or_diff_file_count"]) > 0 for x in out_rows)})
summary.append({"metric": "rows_with_eval_or_status_files", "value": sum(int(x["eval_or_status_file_count"]) > 0 for x in out_rows)})
summary.append({"metric": "rows_with_trajectory_files", "value": sum(int(x["trajectory_file_count"]) > 0 for x in out_rows)})
summary.append({"metric": "suspect_cross_instance_matches", "value": len(suspects)})

by_evidence = Counter(x["evidence_level_from_precise_filename_scan"] for x in out_rows)
for k, v in sorted(by_evidence.items()):
    summary.append({"metric": f"evidence_level::{k}", "value": v})

for col in ["patch_or_diff_file_count", "eval_or_status_file_count", "trajectory_file_count", "prediction_file_count"]:
    bins = Counter()
    for x in out_rows:
        c = int(x[col])
        if c == 0:
            b = "0"
        elif c == 1:
            b = "1"
        elif c <= 3:
            b = "2-3"
        else:
            b = "4+"
        bins[b] += 1
    for k in ["0", "1", "2-3", "4+"]:
        summary.append({"metric": f"{col}_bin::{k}", "value": bins[k]})

with summary_csv.open("w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["metric", "value"])
    w.writeheader()
    w.writerows(summary)

lines = []
lines.append("# A2 Retrospective Budget Artifact Proxy Report — PRECISE")
lines.append("")
lines.append(f"Generated: {datetime.now().isoformat(timespec='seconds')}")
lines.append("")
lines.append("## Why this precise version exists")
lines.append("")
lines.append("The earlier broad scan could over-match repository-level terms such as `astropy` and therefore mix artifacts from different instances.")
lines.append("This version uses strict instance-id/path variants only and does not use generic repository tokens.")
lines.append("")
lines.append("## Critical boundary")
lines.append("")
lines.append("- These are still not exact iteration counts.")
lines.append("- These are still not human-time measurements.")
lines.append("- These are still not token/cost measurements.")
lines.append("- They are strict filename/path artifact proxies.")
lines.append("- Exact A2 budget analysis still requires a prospective logged re-run.")
lines.append("")
lines.append("## Summary")
lines.append("")
for row in summary:
    lines.append(f"- {row['metric']}: {row['value']}")
lines.append("")
lines.append("## Interpretation")
lines.append("")
lines.append("This precise proxy can support claims about strict artifact availability per instance.")
lines.append("It cannot support claims such as exact number of repair iterations.")
lines.append("")
lines.append("## Outputs")
lines.append("")
lines.append(f"- `{proxy_csv}`")
lines.append(f"- `{summary_csv}`")
lines.append(f"- `{debug_csv}`")

report_md.write_text("\n".join(lines) + "\n", encoding="utf-8")

print("DONE")
print("Precise proxy CSV:", proxy_csv)
print("Precise summary CSV:", summary_csv)
print("Precise report:", report_md)
print("Suspect debug:", debug_csv)
print("Rows:", len(out_rows))
print("Suspects:", len(suspects))
