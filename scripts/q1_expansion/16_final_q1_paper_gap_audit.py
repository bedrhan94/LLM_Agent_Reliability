from pathlib import Path
import csv
import re
import zipfile
from datetime import datetime

ROOT = Path.cwd()
OUT = ROOT / "outputs" / "20_q1_manuscript"
PKG = ROOT / "outputs" / "21_q1_submission_package"
TABLES = ROOT / "outputs" / "19_q1_final_tables"

audit_md = OUT / "final_q1_paper_gap_audit.md"
audit_csv = OUT / "final_q1_paper_gap_audit.csv"

checks = []

def add_check(category, item, status, note):
    checks.append({
        "category": category,
        "item": item,
        "status": status,
        "note": note,
    })

def exists_check(category, path, required=True):
    p = ROOT / path
    if p.exists():
        size = p.stat().st_size
        add_check(category, path, "PASS", f"exists, size={size} bytes")
    else:
        add_check(category, path, "FAIL" if required else "WARN", "missing")

required_files = [
    "outputs/20_q1_manuscript/abstract_contributions_rqs.md",
    "outputs/20_q1_manuscript/introduction.md",
    "outputs/20_q1_manuscript/related_work_literature_positioning.md",
    "outputs/20_q1_manuscript/methodology_experimental_design.md",
    "outputs/20_q1_manuscript/results_threats_artifact_text.md",
    "outputs/20_q1_manuscript/references.bib",
    "outputs/20_q1_manuscript/references_formatted.md",
    "outputs/20_q1_manuscript/full_manuscript_draft_combined.md",
    "outputs/20_q1_manuscript/LLM_Agent_Reliability_Q1_Manuscript_Draft_v5_With_Introduction.docx",
    "outputs/LLM_Agent_Reliability_Q1_Submission_Package.zip",
]

required_tables = [
    "outputs/19_q1_final_tables/table_12_manuscript_main_a0_a1_a2_results.csv",
    "outputs/19_q1_final_tables/table_13_a2_provenance_summary.csv",
    "outputs/19_q1_final_tables/table_14_a2_repo_distribution.csv",
    "outputs/19_q1_final_tables/table_15_a2_patch_provenance_status.csv",
    "outputs/19_q1_final_tables/table_11_a2_merged_50_clean_patch_provenance.csv",
]

required_package_files = [
    "outputs/21_q1_submission_package/README.md",
    "outputs/21_q1_submission_package/SHA256SUMS.txt",
    "outputs/21_q1_submission_package/manuscript_text/full_manuscript_draft_combined.md",
    "outputs/21_q1_submission_package/manuscript_text/introduction.md",
    "outputs/21_q1_submission_package/manuscript_text/references.bib",
    "outputs/21_q1_submission_package/tables/table_12_manuscript_main_a0_a1_a2_results.csv",
    "outputs/21_q1_submission_package/audit_reports/trace_a2_50_claim.md",
    "outputs/21_q1_submission_package/audit_reports/a2_resolution_verification_report.md",
]

for f in required_files:
    exists_check("required_manuscript_file", f)

for f in required_tables:
    exists_check("required_table", f)

for f in required_package_files:
    exists_check("required_package_file", f)

# ZIP integrity
zip_path = ROOT / "outputs" / "LLM_Agent_Reliability_Q1_Submission_Package.zip"
if zip_path.exists():
    try:
        with zipfile.ZipFile(zip_path, "r") as z:
            bad = z.testzip()
            names = z.namelist()
        if bad is None:
            add_check("zip_integrity", "submission_zip", "PASS", f"valid zip, files={len(names)}")
        else:
            add_check("zip_integrity", "submission_zip", "FAIL", f"corrupt member={bad}")
    except Exception as e:
        add_check("zip_integrity", "submission_zip", "FAIL", str(e))
else:
    add_check("zip_integrity", "submission_zip", "FAIL", "zip missing")

# Combined manuscript content checks
combined_path = OUT / "full_manuscript_draft_combined.md"
combined = combined_path.read_text(encoding="utf-8", errors="replace") if combined_path.exists() else ""

must_have_terms = [
    ("human-in-the-loop", "A2 HITL framing present"),
    ("not as autonomous", "A2 not autonomous boundary present"),
    ("provenance", "provenance framing present"),
    ("0/10", "A0 result present"),
    ("1/50", "A1 result present"),
    ("50/50", "A2 result present"),
    ("pilot manual/targeted", "pilot20 provenance present"),
    ("patch-level artifacts", "expanded30 patch-level provenance present"),
]

for term, note in must_have_terms:
    if term.lower() in combined.lower():
        add_check("content_required_claims", term, "PASS", note)
    else:
        add_check("content_required_claims", term, "WARN", f"term not found: {note}")

danger_patterns = [
    r"autonomously solved\s+50/50",
    r"model\s+solved\s+50/50",
    r"fully autonomous\s+50/50",
    r"state-of-the-art autonomous",
    r"without human intervention.*50/50",
]

for pat in danger_patterns:
    matches = re.findall(pat, combined, flags=re.IGNORECASE)
    if matches:
        add_check("overclaim_scan", pat, "FAIL", f"dangerous wording found count={len(matches)}")
    else:
        add_check("overclaim_scan", pat, "PASS", "not found")

# Bib check
bib_path = OUT / "references.bib"
if bib_path.exists():
    bib = bib_path.read_text(encoding="utf-8", errors="replace")
    entries = re.findall(r"@\w+\{", bib)
    add_check("references", "bib_entry_count", "PASS" if len(entries) >= 7 else "WARN", f"entries={len(entries)}")
else:
    add_check("references", "bib_entry_count", "FAIL", "references.bib missing")

# Inline citation check: current text has references section, but likely no inline citations
inline_citation_patterns = [
    r"\[Jimenez et al\.",
    r"\(Jimenez et al\.",
    r"\\cite\{",
    r"\[@",
]
inline_found = any(re.search(p, combined) for p in inline_citation_patterns)
if inline_found:
    add_check("references", "inline_citations", "PASS", "inline citation markers found")
else:
    add_check("references", "inline_citations", "WARN", "references exist but inline citations still need insertion before submission")

# Known limitations that are acceptable if stated
known_limits = [
    ("A0 full 50 not available", "10-instance diagnostic subset"),
    ("pilot20 patch files incomplete", "Final repaired patch files are not fully recoverable"),
    ("exact cost metadata unavailable", "retrospective metadata"),
]

for item, phrase in known_limits:
    if phrase.lower() in combined.lower():
        add_check("known_limitations", item, "PASS", f"limitation stated via phrase: {phrase}")
    else:
        add_check("known_limitations", item, "WARN", f"limitation phrase missing: {phrase}")

# Write CSV
with audit_csv.open("w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=["category", "item", "status", "note"])
    writer.writeheader()
    writer.writerows(checks)

# Summary
total = len(checks)
pass_n = sum(1 for c in checks if c["status"] == "PASS")
warn_n = sum(1 for c in checks if c["status"] == "WARN")
fail_n = sum(1 for c in checks if c["status"] == "FAIL")

lines = []
lines.append("# Final Q1 Paper Gap Audit")
lines.append("")
lines.append(f"Generated: {datetime.now().isoformat(timespec='seconds')}")
lines.append("")
lines.append("## Summary")
lines.append("")
lines.append(f"- Total checks: {total}")
lines.append(f"- PASS: {pass_n}")
lines.append(f"- WARN: {warn_n}")
lines.append(f"- FAIL: {fail_n}")
lines.append("")
if fail_n == 0:
    lines.append("Overall verdict: STRUCTURALLY READY DRAFT. Remaining work is mainly citation polishing, journal formatting, and optional strengthening experiments.")
else:
    lines.append("Overall verdict: NOT READY. Fix FAIL items first.")
lines.append("")

lines.append("## Important interpretation")
lines.append("")
lines.append("- A2 must remain framed as guided human-in-the-loop repair, not autonomous model performance.")
lines.append("- A0 is a clean diagnostic subset, not a full 50-instance autonomous baseline.")
lines.append("- Pilot20 A2 rows have resolved evaluation evidence but not fully recoverable final repaired patch files.")
lines.append("- Exact human-time/model-call cost should not be invented if not reconstructable.")
lines.append("")

lines.append("## Remaining paper gaps")
lines.append("")
lines.append("1. Insert inline citations into Introduction, Related Work, and Methodology.")
lines.append("2. Convert the Word draft to the target journal template.")
lines.append("3. Decide whether to keep the title as cost-aware or soften it to provenance-aware/artifact-aware if exact cost data remains unavailable.")
lines.append("4. Add figure/table captions in journal style.")
lines.append("5. Optional: strengthen paper with a second model or agentless-style comparison if time allows.")
lines.append("")

lines.append("## Detailed checks")
lines.append("")
for c in checks:
    lines.append(f"- [{c['status']}] **{c['category']}** / `{c['item']}`: {c['note']}")

audit_md.write_text("\n".join(lines) + "\n", encoding="utf-8")

print("DONE")
print("Audit MD:", audit_md)
print("Audit CSV:", audit_csv)
print("PASS:", pass_n, "WARN:", warn_n, "FAIL:", fail_n)
