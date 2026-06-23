from pathlib import Path
import shutil
import zipfile
import hashlib
from datetime import datetime

ROOT = Path.cwd()

PKG = ROOT / "outputs" / "21_q1_submission_package"
TABLES = PKG / "tables"
TEXT = PKG / "manuscript_text"
SCRIPTS = PKG / "repro_scripts"
AUDIT = PKG / "audit_reports"

for d in [PKG, TABLES, TEXT, SCRIPTS, AUDIT]:
    d.mkdir(parents=True, exist_ok=True)

files_to_copy = [
    # Manuscript text
    ("outputs/20_q1_manuscript/abstract_contributions_rqs.md", TEXT),
    ("outputs/20_q1_manuscript/results_threats_artifact_text.md", TEXT),
    ("outputs/20_q1_manuscript/manuscript_ready_results_notes.md", TEXT),

    # Main tables
    ("outputs/19_q1_final_tables/table_12_manuscript_main_a0_a1_a2_results.csv", TABLES),
    ("outputs/19_q1_final_tables/table_13_a2_provenance_summary.csv", TABLES),
    ("outputs/19_q1_final_tables/table_14_a2_repo_distribution.csv", TABLES),
    ("outputs/19_q1_final_tables/table_15_a2_patch_provenance_status.csv", TABLES),
    ("outputs/19_q1_final_tables/table_11_a2_merged_50_clean_patch_provenance.csv", TABLES),
    ("outputs/19_q1_final_tables/table_10_a2_merged_50_verified_working.csv", TABLES),

    # Cost/provenance logs
    ("outputs/18_q1_costed_hitl/a2_clean_patch_provenance_report.md", AUDIT),
    ("outputs/18_q1_costed_hitl/a2_resolution_verification_report.md", AUDIT),
    ("outputs/18_q1_costed_hitl/a2_merged_50_report.md", AUDIT),
    ("outputs/18_q1_costed_hitl/trace_a2_50_claim.md", AUDIT),
    ("outputs/18_q1_costed_hitl/a2_costed_iteration_log_MERGED_50_VERIFIED_CLEAN_PATCH_PROVENANCE.csv", TABLES),

    # Earlier audit
    ("outputs/15_q1_expansion_audit/focused_q1_existing_artifacts.md", AUDIT),
    ("outputs/15_q1_expansion_audit/focused_q1_csv_schema_summary.csv", AUDIT),

    # Repro scripts
    ("scripts/q1_expansion/01_focus_existing_artifacts.py", SCRIPTS),
    ("scripts/q1_expansion/02_build_existing_q1_tables.py", SCRIPTS),
    ("scripts/q1_expansion/03_extract_a2_cost_skeleton.py", SCRIPTS),
    ("scripts/q1_expansion/04_find_missing_a2_20.py", SCRIPTS),
    ("scripts/q1_expansion/05_trace_a2_50_claim.py", SCRIPTS),
    ("scripts/q1_expansion/06_merge_a2_20_30_cost_log.py", SCRIPTS),
    ("scripts/q1_expansion/07_verify_a2_resolved_from_summaries.py", SCRIPTS),
    ("scripts/q1_expansion/08_clean_a2_patch_provenance.py", SCRIPTS),
    ("scripts/q1_expansion/09_build_manuscript_ready_q1_tables.py", SCRIPTS),
]

copied = []
missing = []

for rel, dest in files_to_copy:
    src = ROOT / rel
    if src.exists():
        out = dest / src.name
        shutil.copy2(src, out)
        copied.append(out)
    else:
        missing.append(rel)

def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

checksum_lines = []
for p in sorted(copied):
    checksum_lines.append(f"{sha256(p)}  {p.relative_to(PKG)}")

(PKG / "SHA256SUMS.txt").write_text("\n".join(checksum_lines) + "\n", encoding="utf-8")

readme = []
readme.append("# Q1 Submission Package")
readme.append("")
readme.append(f"Generated: {datetime.now().isoformat(timespec='seconds')}")
readme.append("")
readme.append("## Core claim")
readme.append("")
readme.append("This package supports a Q1-style reliability framing for LLM software-repair agents.")
readme.append("")
readme.append("- A0 clean autonomous diagnostic subset: 0/10 resolved.")
readme.append("- A1 full 50-instance human-engineered single-shot prompt: 1/50 resolved.")
readme.append("- A2 failure-guided human-in-the-loop repair: 50/50 resolved with explicit provenance separation.")
readme.append("")
readme.append("## A2 provenance")
readme.append("")
readme.append("- `pilot20_manual_targeted_repairs`: 20 resolved instances with evaluation-report evidence.")
readme.append("- `expanded30_e3_batches_01_03`: 30 resolved instances with patch-level artifacts.")
readme.append("")
readme.append("## Important limitation")
readme.append("")
readme.append("A2 must not be presented as autonomous model performance. It is a guided human-in-the-loop repair condition. The pilot20 block has resolved evaluation evidence but final repaired patch files are not fully recoverable in the current artifact tree.")
readme.append("")
readme.append("## Main files")
readme.append("")
readme.append("- `manuscript_text/abstract_contributions_rqs.md`")
readme.append("- `manuscript_text/results_threats_artifact_text.md`")
readme.append("- `tables/table_12_manuscript_main_a0_a1_a2_results.csv`")
readme.append("- `tables/table_13_a2_provenance_summary.csv`")
readme.append("- `tables/table_11_a2_merged_50_clean_patch_provenance.csv`")
readme.append("- `audit_reports/trace_a2_50_claim.md`")
readme.append("- `audit_reports/a2_resolution_verification_report.md`")
readme.append("")
readme.append("## Missing files during packaging")
if missing:
    for m in missing:
        readme.append(f"- {m}")
else:
    readme.append("- None")
readme.append("")

(PKG / "README.md").write_text("\n".join(readme), encoding="utf-8")

zip_path = ROOT / "outputs" / "LLM_Agent_Reliability_Q1_Submission_Package.zip"
if zip_path.exists():
    zip_path.unlink()

with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as z:
    for p in sorted(PKG.rglob("*")):
        if p.is_file():
            z.write(p, p.relative_to(PKG.parent))

print("DONE")
print("Package dir:", PKG)
print("ZIP:", zip_path)
print("Copied files:", len(copied))
print("Missing files:", len(missing))
if missing:
    for m in missing:
        print("MISSING:", m)
