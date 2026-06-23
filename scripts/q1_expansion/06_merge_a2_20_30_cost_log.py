from pathlib import Path
import csv
import re
from collections import Counter

ROOT = Path.cwd()
OUT_COST = ROOT / "outputs" / "18_q1_costed_hitl"
OUT_TABLE = ROOT / "outputs" / "19_q1_final_tables"
OUT_COST.mkdir(parents=True, exist_ok=True)
OUT_TABLE.mkdir(parents=True, exist_ok=True)

SKELETON_30 = OUT_COST / "a2_costed_iteration_log_AUTO_SKELETON.csv"
PILOT20 = ROOT / "outputs/09_final_pilot_lock/_final_summary/pilot20_unique_resolved_summary.csv"
MANIFEST = ROOT / "outputs/12_swebench_expanded/e3_50_plan/e3_target50_manifest_balanced.csv"

def read_csv(path):
    with path.open("r", encoding="utf-8", errors="replace", newline="") as f:
        return list(csv.DictReader(f))

def write_csv(path, rows, fieldnames):
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fieldnames})

def infer_repo(instance_id):
    return instance_id.split("__", 1)[0] if "__" in instance_id else instance_id.split("-", 1)[0]

def extract_version_from_text(s):
    nums = []
    for pat in [r"_v(\d+)", r"-v(\d+)", r"v(\d+)"]:
        nums += [int(x) for x in re.findall(pat, s)]
    return max(nums) if nums else ""

def instance_variants(instance_id):
    variants = {instance_id}
    variants.add(instance_id.replace("__", "_"))
    variants.add(instance_id.replace("-", "_"))
    if "__" in instance_id:
        org, repo_issue = instance_id.split("__", 1)
        variants.add(repo_issue)
        variants.add(repo_issue.replace("-", "_"))
        variants.add(repo_issue.replace("-", ""))
        if "-" in repo_issue:
            repo, issue = repo_issue.rsplit("-", 1)
            variants.add(issue)
            variants.add(repo + issue)
            variants.add(repo + "_" + issue)
    return sorted(variants, key=len, reverse=True)

def find_artifacts_for_instance(instance_id):
    roots = [
        ROOT / "outputs/03_swebench_eval",
        ROOT / "outputs/09_final_pilot_lock",
        ROOT / "outputs/13_human_prompt_ablation",
        ROOT / "outputs/12_swebench_expanded",
    ]
    variants = [v.lower() for v in instance_variants(instance_id)]
    hits = []
    for root in roots:
        if not root.exists():
            continue
        for p in root.rglob("*"):
            if not p.is_file():
                continue
            rel = str(p.relative_to(ROOT))
            low = rel.lower()
            if any(v in low for v in variants):
                hits.append(p)
    return sorted(set(hits), key=lambda p: str(p.relative_to(ROOT)))

def get_manifest_ids():
    rows = read_csv(MANIFEST)
    ids = []
    for r in rows:
        for v in r.values():
            s = str(v)
            if "__" in s and re.search(r"-\d+", s):
                ids.append(s.strip())
                break
    return ids

fields = [
    "instance_id",
    "repo",
    "batch",
    "protocol",
    "model",
    "source_provenance",
    "initial_failure_mode",
    "iteration_count_to_resolve_auto_lower_bound",
    "unique_version_numbers_detected",
    "max_version_detected",
    "manual_json_artifact_count",
    "report_json_count",
    "patch_artifact_count",
    "human_minutes_total",
    "model_calls_total",
    "test_runs_total",
    "intervention_types",
    "final_patch_author",
    "resolved_inferred_from_reports",
    "patch_path",
    "eval_report_path",
    "notes",
]

rows30 = read_csv(SKELETON_30) if SKELETON_30.exists() else []
merged = []

for r in rows30:
    nr = {k: r.get(k, "") for k in fields}
    nr["source_provenance"] = "expanded30_e3_batches_01_03"
    nr["eval_report_path"] = ""
    if not nr.get("resolved_inferred_from_reports"):
        # expanded batch 02/03 reports often exist as separate final summaries;
        # keep unresolved unknown visible for verification
        nr["resolved_inferred_from_reports"] = "TODO_VERIFY"
    merged.append(nr)

pilot_rows = read_csv(PILOT20)
for r in pilot_rows:
    inst = r.get("instance_id", "").strip()
    if not inst:
        continue

    report_path = r.get("report_path", "").strip()
    resolved = "True" if str(r.get("resolved_instances", "")).strip() == "1" else "False"
    report_name = r.get("report_name", "")
    version = extract_version_from_text(report_name + " " + report_path)

    hits = find_artifacts_for_instance(inst)
    patch_hits = [p for p in hits if p.suffix.lower() in {".patch", ".diff"}]
    json_hits = [p for p in hits if p.suffix.lower() == ".json"]
    jsonl_hits = [p for p in hits if p.suffix.lower() == ".jsonl"]
    log_hits = [p for p in hits if p.suffix.lower() in {".txt", ".log", ".md"}]

    final_patch = ""
    if patch_hits:
        # prefer explicit repaired/manual artifacts over A1 single-shot patches
        preferred = [
            p for p in patch_hits
            if "repaired" in str(p).lower() or "manual" in str(p).lower() or "targeted" in str(p).lower()
        ]
        final_patch = str((preferred[-1] if preferred else patch_hits[-1]).relative_to(ROOT))

    lower_bound = max(
        1,
        int(version) if str(version).isdigit() else 1,
        len(patch_hits) if patch_hits else 1,
    )

    merged.append({
        "instance_id": inst,
        "repo": infer_repo(inst),
        "batch": "pilot20",
        "protocol": "A2_costed_HITL",
        "model": "mixed_local_api_plus_HITL",
        "source_provenance": "pilot20_manual_targeted_repairs",
        "initial_failure_mode": "TODO_from_pilot_case_summary_or_A1_analysis",
        "iteration_count_to_resolve_auto_lower_bound": lower_bound,
        "unique_version_numbers_detected": str(version) if version else "",
        "max_version_detected": str(version) if version else "",
        "manual_json_artifact_count": len(json_hits),
        "report_json_count": 1 if report_path else len(json_hits),
        "patch_artifact_count": len(patch_hits),
        "human_minutes_total": "TODO_MANUAL",
        "model_calls_total": "TODO_OR_INFER_FROM_LOGS",
        "test_runs_total": 1,
        "intervention_types": "M2;M3;M7;M8;M9_VERIFY",
        "final_patch_author": "manual_or_targeted_repair",
        "resolved_inferred_from_reports": resolved,
        "patch_path": final_patch,
        "eval_report_path": report_path,
        "notes": "Merged from pilot20 resolved summary; verify exact patch path/human minutes before manuscript.",
    })

# Deduplicate by instance_id: if duplicate, prefer expanded30 if it has patch_path, otherwise pilot row.
dedup = {}
for r in merged:
    inst = r["instance_id"]
    if inst not in dedup:
        dedup[inst] = r
    else:
        old = dedup[inst]
        old_score = int(bool(old.get("patch_path"))) + int(old.get("resolved_inferred_from_reports") == "True")
        new_score = int(bool(r.get("patch_path"))) + int(r.get("resolved_inferred_from_reports") == "True")
        if new_score > old_score:
            dedup[inst] = r

final_rows = [dedup[k] for k in sorted(dedup)]

write_csv(OUT_COST / "a2_costed_iteration_log_MERGED_50_WORKING.csv", final_rows, fields)
write_csv(OUT_TABLE / "table_08_a2_merged_50_cost_log_working.csv", final_rows, fields)

manifest_ids = get_manifest_ids()
found = {r["instance_id"] for r in final_rows}

coverage_rows = []
for inst in manifest_ids:
    coverage_rows.append({
        "instance_id": inst,
        "repo": infer_repo(inst),
        "in_manifest": "True",
        "a2_merged_artifacts_found": str(inst in found),
        "source_provenance": dedup.get(inst, {}).get("source_provenance", ""),
        "resolved": dedup.get(inst, {}).get("resolved_inferred_from_reports", ""),
        "patch_path": dedup.get(inst, {}).get("patch_path", ""),
        "eval_report_path": dedup.get(inst, {}).get("eval_report_path", ""),
    })

write_csv(
    OUT_TABLE / "table_09_manifest_vs_a2_merged_50_coverage.csv",
    coverage_rows,
    ["instance_id", "repo", "in_manifest", "a2_merged_artifacts_found", "source_provenance", "resolved", "patch_path", "eval_report_path"]
)

prov_counts = Counter(r["source_provenance"] for r in final_rows)
resolved_counts = Counter(r["resolved_inferred_from_reports"] for r in final_rows)
repo_counts = Counter(r["repo"] for r in final_rows)

lines = []
lines.append("# A2 Merged 50 Working Cost Log Report")
lines.append("")
lines.append(f"- Merged unique instances: {len(final_rows)}")
lines.append(f"- Manifest instances: {len(manifest_ids)}")
lines.append(f"- Manifest coverage: {sum(1 for x in manifest_ids if x in found)}/{len(manifest_ids)}")
lines.append("")
lines.append("## Source provenance")
for k, v in sorted(prov_counts.items()):
    lines.append(f"- {k}: {v}")
lines.append("")
lines.append("## Resolved status")
for k, v in sorted(resolved_counts.items()):
    lines.append(f"- {k}: {v}")
lines.append("")
lines.append("## Repo distribution")
for k, v in repo_counts.most_common():
    lines.append(f"- {k}: {v}")
lines.append("")
lines.append("## Manuscript caution")
lines.append("- This file supports the 50-instance A2 claim only as a working provenance merge.")
lines.append("- Q1 manuscript must report the two A2 provenance blocks separately: pilot20 and expanded30.")
lines.append("- Human minutes and model-call counts remain TODO and must be filled or explicitly treated as unavailable retrospective metadata.")
lines.append("- Rows with TODO_VERIFY must be verified from final batch summaries before final manuscript tables.")

(OUT_COST / "a2_merged_50_report.md").write_text("\n".join(lines), encoding="utf-8")

print("DONE")
print(OUT_COST / "a2_costed_iteration_log_MERGED_50_WORKING.csv")
print(OUT_TABLE / "table_09_manifest_vs_a2_merged_50_coverage.csv")
print(OUT_COST / "a2_merged_50_report.md")
