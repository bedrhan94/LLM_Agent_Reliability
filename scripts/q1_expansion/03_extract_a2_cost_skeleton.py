from pathlib import Path
import csv
import json
import re
from collections import Counter

ROOT = Path.cwd()
REPORT_ROOT = ROOT / "outputs" / "12_swebench_expanded" / "e3_50_reports"
RUN_ROOT = ROOT / "outputs" / "12_swebench_expanded" / "e3_50_runs"
OUT_COST = ROOT / "outputs" / "18_q1_costed_hitl"
OUT_TABLE = ROOT / "outputs" / "19_q1_final_tables"
OUT_COST.mkdir(parents=True, exist_ok=True)
OUT_TABLE.mkdir(parents=True, exist_ok=True)

def read_csv(path):
    with path.open("r", encoding="utf-8", errors="replace", newline="") as f:
        return list(csv.DictReader(f))

def write_csv(path, rows, fieldnames):
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fieldnames})

def load_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8", errors="replace"))
    except Exception:
        return None

def find_resolved_value(obj):
    if isinstance(obj, dict):
        for k, v in obj.items():
            lk = str(k).lower()
            if lk in {"resolved", "is_resolved"} and isinstance(v, bool):
                return v
            if lk in {"status", "outcome", "result"} and isinstance(v, str):
                sv = v.strip().lower()
                if sv in {"resolved", "pass", "passed", "success", "succeeded"}:
                    return True
                if sv in {"unresolved", "fail", "failed", "error"}:
                    return False
        for v in obj.values():
            ans = find_resolved_value(v)
            if ans is not None:
                return ans
    elif isinstance(obj, list):
        for v in obj:
            ans = find_resolved_value(v)
            if ans is not None:
                return ans
    return None

def extract_version(path):
    s = path.name
    nums = []
    for pat in [r"_v(\d+)", r"-v(\d+)", r"v(\d+)"]:
        nums += [int(x) for x in re.findall(pat, s)]
    return max(nums) if nums else None

def infer_repo(instance_id):
    if "__" in instance_id:
        return instance_id.split("__", 1)[0]
    return instance_id.split("-", 1)[0]

def get_manifest_instances():
    candidates = [
        ROOT / "outputs/12_swebench_expanded/e3_50_plan/e3_target50_manifest_balanced.csv",
        ROOT / "outputs/12_swebench_expanded/e3_50_plan/e3_target50_manifest.csv",
    ]
    for p in candidates:
        if not p.exists():
            continue
        rows = read_csv(p)
        ids = []
        for r in rows:
            found = ""
            for v in r.values():
                v = str(v)
                if "__" in v and re.search(r"-\d+", v):
                    found = v.strip()
                    break
            if found:
                ids.append(found)
        if ids:
            return p, ids
    return None, []

def is_instance_dir(p):
    return p.is_dir() and "__" in p.name and re.search(r"-\d+", p.name)

instance_rows = []
debug_rows = []

if REPORT_ROOT.exists():
    for batch_dir in sorted(REPORT_ROOT.glob("batch_*")):
        if not batch_dir.is_dir():
            continue
        if not re.fullmatch(r"batch_\d+", batch_dir.name):
            continue

        for inst_dir in sorted(batch_dir.iterdir()):
            if not is_instance_dir(inst_dir):
                continue

            instance_id = inst_dir.name
            batch = batch_dir.name

            manual_jsons = []
            for p in inst_dir.rglob("*.json"):
                low = p.name.lower()
                if "manual" in low and "registration" not in low:
                    manual_jsons.append(p)
            manual_jsons = sorted(manual_jsons)

            report_jsons = sorted(inst_dir.rglob("report.json"))
            resolved_values = []
            for p in report_jsons:
                obj = load_json(p)
                val = find_resolved_value(obj)
                if val is not None:
                    resolved_values.append(val)

            if True in resolved_values:
                resolved = "True"
            elif False in resolved_values:
                resolved = "False"
            else:
                resolved = ""

            inst_patches = sorted(list(inst_dir.rglob("*.patch")) + list(inst_dir.rglob("*.diff")))

            run_manual_dir = RUN_ROOT / batch / "manual_repairs"
            run_manual_patches = []
            if run_manual_dir.exists():
                run_manual_patches = sorted(run_manual_dir.glob(f"{instance_id}*.patch"))

            all_patch_artifacts = sorted(set(inst_patches + run_manual_patches))

            versions = []
            for p in manual_jsons + all_patch_artifacts + report_jsons:
                v = extract_version(p)
                if v is not None:
                    versions.append(v)

            unique_versions = sorted(set(versions))
            max_version = max(unique_versions) if unique_versions else ""

            lower_bound_attempts = max(
                len(unique_versions),
                len(manual_jsons),
                len(run_manual_patches),
                len(report_jsons),
                1 if all_patch_artifacts else 0,
            )

            final_patch = ""
            if inst_dir.joinpath("patch.diff").exists():
                final_patch = str(inst_dir.joinpath("patch.diff").relative_to(ROOT))
            elif all_patch_artifacts:
                final_patch = str(all_patch_artifacts[-1].relative_to(ROOT))

            if manual_jsons or run_manual_patches:
                final_patch_author = "HITL_or_manual_repair"
                intervention_types = "M7;M8;M9_VERIFY"
            else:
                final_patch_author = "autonomous_or_unknown"
                intervention_types = "TODO"

            row = {
                "instance_id": instance_id,
                "repo": infer_repo(instance_id),
                "batch": batch,
                "protocol": "A2_costed_HITL",
                "model": "qwen3:8b_plus_HITL",
                "initial_failure_mode": "TODO_from_A1_or_A0_failure_taxonomy",
                "iteration_count_to_resolve_auto_lower_bound": lower_bound_attempts,
                "unique_version_numbers_detected": ";".join(map(str, unique_versions)),
                "max_version_detected": max_version,
                "manual_json_artifact_count": len(manual_jsons),
                "report_json_count": len(report_jsons),
                "patch_artifact_count": len(all_patch_artifacts),
                "human_minutes_total": "TODO_MANUAL",
                "model_calls_total": "TODO_OR_INFER_FROM_LOGS",
                "test_runs_total": len(report_jsons),
                "intervention_types": intervention_types,
                "final_patch_author": final_patch_author,
                "resolved_inferred_from_reports": resolved,
                "patch_path": final_patch,
                "notes": "Auto skeleton; verify human time/model calls/interventions before manuscript.",
            }
            instance_rows.append(row)

            debug_rows.append({
                "instance_id": instance_id,
                "batch": batch,
                "manual_jsons": " | ".join(str(p.relative_to(ROOT)) for p in manual_jsons[:20]),
                "reports": " | ".join(str(p.relative_to(ROOT)) for p in report_jsons[:20]),
                "patches": " | ".join(str(p.relative_to(ROOT)) for p in all_patch_artifacts[:20]),
            })

fields = [
    "instance_id",
    "repo",
    "batch",
    "protocol",
    "model",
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
    "notes",
]

write_csv(OUT_COST / "a2_costed_iteration_log_AUTO_SKELETON.csv", instance_rows, fields)
write_csv(OUT_TABLE / "table_06_a2_cost_skeleton.csv", instance_rows, fields)

write_csv(
    OUT_COST / "a2_costed_iteration_log_DEBUG_PATHS.csv",
    debug_rows,
    ["instance_id", "batch", "manual_jsons", "reports", "patches"]
)

# Manifest coverage
manifest_path, manifest_ids = get_manifest_instances()
found = {r["instance_id"] for r in instance_rows}

coverage_rows = []
for inst in manifest_ids:
    coverage_rows.append({
        "instance_id": inst,
        "repo": infer_repo(inst),
        "in_manifest": "True",
        "a2_artifacts_found": str(inst in found),
    })

for inst in sorted(found - set(manifest_ids)):
    coverage_rows.append({
        "instance_id": inst,
        "repo": infer_repo(inst),
        "in_manifest": "False_or_manifest_not_detected",
        "a2_artifacts_found": "True",
    })

write_csv(
    OUT_TABLE / "table_07_manifest_vs_a2_artifact_coverage.csv",
    coverage_rows,
    ["instance_id", "repo", "in_manifest", "a2_artifacts_found"]
)

# Summary report
batch_counts = Counter(r["batch"] for r in instance_rows)
repo_counts = Counter(r["repo"] for r in instance_rows)
resolved_counts = Counter(r["resolved_inferred_from_reports"] or "unknown" for r in instance_rows)

lines = []
lines.append("# A2 Cost Skeleton Extraction Report")
lines.append("")
lines.append(f"Report root: `{REPORT_ROOT}`")
lines.append(f"Manifest used: `{manifest_path.relative_to(ROOT) if manifest_path else 'NOT_FOUND'}`")
lines.append("")
lines.append("## Extracted A2/HITL artifacts")
lines.append(f"- Instance rows extracted: {len(instance_rows)}")
lines.append(f"- Manifest instances detected: {len(manifest_ids)}")
lines.append(f"- Manifest instances with A2 artifacts: {sum(1 for x in manifest_ids if x in found)}")
lines.append(f"- A2 artifact instances not in manifest: {len(found - set(manifest_ids))}")
lines.append("")
lines.append("## By batch")
for k, v in sorted(batch_counts.items()):
    lines.append(f"- {k}: {v}")
lines.append("")
lines.append("## By repo")
for k, v in repo_counts.most_common():
    lines.append(f"- {k}: {v}")
lines.append("")
lines.append("## Resolved inferred from report.json")
for k, v in sorted(resolved_counts.items()):
    lines.append(f"- {k}: {v}")
lines.append("")
lines.append("## Important caution")
lines.append("- `iteration_count_to_resolve_auto_lower_bound` is inferred from detected versions, manual JSONs, reports, and patches.")
lines.append("- `human_minutes_total`, `model_calls_total`, and detailed `intervention_types` still require manual verification.")
lines.append("- Use this as the working cost log, not as final manuscript evidence without checking.")

(OUT_COST / "a2_cost_skeleton_extraction_report.md").write_text("\n".join(lines), encoding="utf-8")

print("DONE")
print("Generated:")
print("-", (OUT_COST / "a2_costed_iteration_log_AUTO_SKELETON.csv").relative_to(ROOT))
print("-", (OUT_COST / "a2_costed_iteration_log_DEBUG_PATHS.csv").relative_to(ROOT))
print("-", (OUT_TABLE / "table_06_a2_cost_skeleton.csv").relative_to(ROOT))
print("-", (OUT_TABLE / "table_07_manifest_vs_a2_artifact_coverage.csv").relative_to(ROOT))
print("-", (OUT_COST / "a2_cost_skeleton_extraction_report.md").relative_to(ROOT))
