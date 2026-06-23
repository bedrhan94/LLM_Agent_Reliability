from pathlib import Path
import csv
import json
from collections import Counter, defaultdict

ROOT = Path.cwd()
OUT = ROOT / "outputs" / "19_q1_final_tables"
OUT.mkdir(parents=True, exist_ok=True)

def read_csv(path):
    with path.open("r", encoding="utf-8", errors="replace", newline="") as f:
        return list(csv.DictReader(f))

def write_csv(path, rows, fieldnames):
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fieldnames})

def find_files(pattern):
    return sorted(ROOT.glob(pattern))

def safe_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8", errors="replace"))
    except Exception:
        return None

# ---------------------------------------------------------------------
# 1) Locate known final-analysis files
# ---------------------------------------------------------------------
expected = {
    "a0_a1_a2_final_comparison": ROOT / "outputs/14_final_analysis/tables/a0_a1_a2_final_comparison.csv",
    "a0_a1_a2_report": ROOT / "outputs/14_final_analysis/reports/a0_a1_a2_final_comparison.md",
    "pilot20_summary": ROOT / "outputs/09_final_pilot_lock/_final_summary/pilot20_unique_resolved_summary.csv",
    "batch01_status": ROOT / "outputs/12_swebench_expanded/e3_50_reports/batch_01/final_lock/batch_01_final_status.csv",
    "batch01_summary": ROOT / "outputs/12_swebench_expanded/e3_50_reports/batch_01/final_lock/batch_01_final_summary.json",
    "e3_target50_manifest": ROOT / "outputs/12_swebench_expanded/e3_50_plan/e3_target50_manifest.csv",
    "e3_target50_manifest_balanced": ROOT / "outputs/12_swebench_expanded/e3_50_plan/e3_target50_manifest_balanced.csv",
}

artifact_rows = []
for name, path in expected.items():
    artifact_rows.append({
        "artifact_name": name,
        "path": str(path.relative_to(ROOT)),
        "exists": str(path.exists()),
        "size_bytes": path.stat().st_size if path.exists() else "",
    })

write_csv(
    OUT / "table_00_expected_artifacts_status.csv",
    artifact_rows,
    ["artifact_name", "path", "exists", "size_bytes"]
)

# ---------------------------------------------------------------------
# 2) Copy/normalize A0-A1-A2 protocol table if available
# ---------------------------------------------------------------------
protocol_rows = []
src = expected["a0_a1_a2_final_comparison"]
if src.exists():
    rows = read_csv(src)
    for r in rows:
        protocol_rows.append({
            "protocol": r.get("protocol", r.get("method", r.get("run_name", ""))),
            "model": r.get("model", ""),
            "completed": r.get("completed", r.get("completed_count", "")),
            "resolved": r.get("resolved", r.get("resolved_count", "")),
            "success_rate": r.get("success_rate", r.get("resolved_rate", "")),
            "patch_produced_count": r.get("patch_produced_count", ""),
            "main_failures": r.get("main_failures", r.get("failure_summary", "")),
            "source_file": str(src.relative_to(ROOT)),
        })
else:
    protocol_rows.append({
        "protocol": "MISSING",
        "model": "",
        "completed": "",
        "resolved": "",
        "success_rate": "",
        "patch_produced_count": "",
        "main_failures": "",
        "source_file": str(src.relative_to(ROOT)),
    })

write_csv(
    OUT / "table_01_existing_protocol_summary.csv",
    protocol_rows,
    ["protocol", "model", "completed", "resolved", "success_rate", "patch_produced_count", "main_failures", "source_file"]
)

# ---------------------------------------------------------------------
# 3) Batch/manual repair coverage from e3_50_reports
# ---------------------------------------------------------------------
manual_jsons = sorted((ROOT / "outputs/12_swebench_expanded/e3_50_reports").glob("batch_*/*/*manual*.json"))
manual_by_batch = Counter()
manual_by_repo = Counter()
manual_instances = set()

for p in manual_jsons:
    rel = p.relative_to(ROOT)
    parts = rel.parts
    batch = ""
    inst = ""
    for part in parts:
        if part.startswith("batch_"):
            batch = part
        if "__" in part and "-" in part:
            inst = part
    if batch:
        manual_by_batch[batch] += 1
    if inst:
        manual_instances.add(inst)
        manual_by_repo[inst.split("__")[0]] += 1

batch_rows = []
for batch in sorted(manual_by_batch):
    batch_rows.append({
        "batch": batch,
        "manual_json_artifacts": manual_by_batch[batch],
    })

write_csv(
    OUT / "table_02_manual_artifact_coverage_by_batch.csv",
    batch_rows,
    ["batch", "manual_json_artifacts"]
)

repo_rows = []
for repo, n in manual_by_repo.most_common():
    repo_rows.append({
        "repo_prefix": repo,
        "manual_artifacts": n,
    })

write_csv(
    OUT / "table_03_manual_artifact_coverage_by_repo.csv",
    repo_rows,
    ["repo_prefix", "manual_artifacts"]
)

# ---------------------------------------------------------------------
# 4) Patch inventory
# ---------------------------------------------------------------------
patches = sorted((ROOT / "outputs/12_swebench_expanded").glob("**/*.patch")) + sorted((ROOT / "outputs/12_swebench_expanded").glob("**/*.diff"))
patch_rows = []
for p in patches:
    rel = str(p.relative_to(ROOT))
    kind = "manual" if "manual" in rel.lower() else "general_or_other"
    size = p.stat().st_size
    patch_rows.append({
        "path": rel,
        "kind": kind,
        "size_bytes": size,
    })

write_csv(
    OUT / "table_04_patch_inventory_existing.csv",
    patch_rows,
    ["path", "kind", "size_bytes"]
)

# ---------------------------------------------------------------------
# 5) Manifest/instance coverage
# ---------------------------------------------------------------------
manifest_paths = [
    expected["e3_target50_manifest_balanced"],
    expected["e3_target50_manifest"],
    ROOT / "outputs/12_swebench_expanded/e3_50_plan/e3_next30_selected_instances_balanced.csv",
    ROOT / "outputs/12_swebench_expanded/e3_50_plan/e3_next30_selected_instances.csv",
]

manifest_rows = []
for p in manifest_paths:
    if not p.exists():
        manifest_rows.append({
            "manifest_path": str(p.relative_to(ROOT)),
            "exists": "False",
            "rows": "",
            "columns": "",
        })
        continue
    rows = read_csv(p)
    cols = list(rows[0].keys()) if rows else []
    manifest_rows.append({
        "manifest_path": str(p.relative_to(ROOT)),
        "exists": "True",
        "rows": len(rows),
        "columns": " | ".join(cols),
    })

write_csv(
    OUT / "table_05_manifest_coverage.csv",
    manifest_rows,
    ["manifest_path", "exists", "rows", "columns"]
)

# ---------------------------------------------------------------------
# 6) Q1 gap report
# ---------------------------------------------------------------------
gap = []
gap.append("# Q1 Expansion Gap Report")
gap.append("")
gap.append("## Existing artifact status")
for r in artifact_rows:
    gap.append(f"- {r['artifact_name']}: exists={r['exists']} path=`{r['path']}`")

gap.append("")
gap.append("## Existing protocol summary")
for r in protocol_rows:
    gap.append(
        f"- {r['protocol']}: completed={r['completed']}, resolved={r['resolved']}, "
        f"success_rate={r['success_rate']}, patch_produced_count={r['patch_produced_count']}"
    )

gap.append("")
gap.append("## Manual repair coverage")
gap.append(f"- Manual JSON artifacts detected: {len(manual_jsons)}")
gap.append(f"- Unique manual instance folders detected: {len(manual_instances)}")
for batch, n in sorted(manual_by_batch.items()):
    gap.append(f"- {batch}: {n} manual JSON artifacts")

gap.append("")
gap.append("## Patch inventory")
gap.append(f"- Total patch/diff artifacts under outputs/12_swebench_expanded: {len(patches)}")
gap.append(f"- Manual patch artifacts: {sum(1 for r in patch_rows if r['kind'] == 'manual')}")
gap.append(f"- General/other patch artifacts: {sum(1 for r in patch_rows if r['kind'] != 'manual')}")

gap.append("")
gap.append("## Q1-critical missing items to complete")
gap.append("- A0 must either be completed on the same 50 instances or moved out of the main comparison.")
gap.append("- A2 needs an instance-level cost log: human minutes, iterations, model calls, test runs, and intervention types.")
gap.append("- A1 must be repeated with at least one second model, preferably qwen2.5-coder:7b.")
gap.append("- A scaffolded Agentless-style localization-repair-validation baseline should be added.")
gap.append("- Failure taxonomy should be coded per instance, ideally with a second coder/agreement check.")
gap.append("- Final manuscript should frame the work as cost-aware reliability evaluation, not as an autonomous SOTA repair agent.")

(OUT / "q1_gap_report_existing.md").write_text("\n".join(gap), encoding="utf-8")

print("DONE")
print("Generated:")
for p in sorted(OUT.glob("table_*.csv")):
    print("-", p.relative_to(ROOT))
print("-", (OUT / "q1_gap_report_existing.md").relative_to(ROOT))
