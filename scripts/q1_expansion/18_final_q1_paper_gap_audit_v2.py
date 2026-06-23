from pathlib import Path
import csv
import re
import zipfile
import shutil
import hashlib
from datetime import datetime

ROOT = Path.cwd()
OUT = ROOT / "outputs" / "20_q1_manuscript"
PKG = ROOT / "outputs" / "21_q1_submission_package"
TEXT = PKG / "manuscript_text"
AUDIT = PKG / "audit_reports"

AUDIT.mkdir(parents=True, exist_ok=True)

combined = OUT / "full_manuscript_draft_combined_cited.md"
word = OUT / "LLM_Agent_Reliability_Q1_Manuscript_Draft_v6_Inline_Citations.docx"
zip_path = ROOT / "outputs" / "LLM_Agent_Reliability_Q1_Submission_Package.zip"

audit_md = OUT / "final_q1_paper_gap_audit_v2.md"
audit_csv = OUT / "final_q1_paper_gap_audit_v2.csv"

checks = []

def add(category, item, status, note):
    checks.append({
        "category": category,
        "item": item,
        "status": status,
        "note": note,
    })

def check_exists(path, category):
    p = ROOT / path
    if p.exists():
        add(category, path, "PASS", f"exists, size={p.stat().st_size} bytes")
    else:
        add(category, path, "FAIL", "missing")

required = [
    "outputs/20_q1_manuscript/full_manuscript_draft_combined_cited.md",
    "outputs/20_q1_manuscript/LLM_Agent_Reliability_Q1_Manuscript_Draft_v6_Inline_Citations.docx",
    "outputs/20_q1_manuscript/references.bib",
    "outputs/20_q1_manuscript/references_formatted.md",
    "outputs/19_q1_final_tables/table_12_manuscript_main_a0_a1_a2_results.csv",
    "outputs/19_q1_final_tables/table_13_a2_provenance_summary.csv",
    "outputs/19_q1_final_tables/table_15_a2_patch_provenance_status.csv",
    "outputs/21_q1_submission_package/README.md",
    "outputs/21_q1_submission_package/SHA256SUMS.txt",
    "outputs/LLM_Agent_Reliability_Q1_Submission_Package.zip",
]

for r in required:
    check_exists(r, "required_files")

text = combined.read_text(encoding="utf-8", errors="replace") if combined.exists() else ""

# Core claims
core_terms = {
    "A0 0/10": "0/10",
    "A1 1/50": "1/50",
    "A2 50/50": "50/50",
    "HITL boundary": "human-in-the-loop",
    "not autonomous boundary": "not interpret this as autonomous",
    "provenance": "provenance",
    "pilot20": "20 pilot",
    "expanded30": "30 expanded",
    "patch-level artifacts": "patch-level artifacts",
    "not SOTA autonomous": "not as a new autonomous state-of-the-art",
}

for item, term in core_terms.items():
    add("core_claims", item, "PASS" if term.lower() in text.lower() else "WARN", f"searched term: {term}")

# Inline citations
citation_terms = [
    "[Jimenez et al., 2023]",
    "[Yang et al., 2024]",
    "[Xia et al., 2024]",
    "[Zhang et al., 2024]",
    "[Badertdinov et al., 2025; Aleithan et al., 2024]",
    "[Xie et al., 2025]",
]

for c in citation_terms:
    add("inline_citations", c, "PASS" if c in text else "WARN", "inline citation marker check")

# Overclaim scan
danger_patterns = [
    r"autonomously solved\s+50/50",
    r"model\s+solved\s+50/50",
    r"fully autonomous\s+50/50",
    r"without human intervention.*50/50",
    r"A2\s+.*autonomous model performance",
]

for pat in danger_patterns:
    found = re.findall(pat, text, flags=re.IGNORECASE | re.DOTALL)
    add("overclaim_scan", pat, "FAIL" if found else "PASS", f"matches={len(found)}")

# Known limitations
limitations = {
    "A0 subset limitation": "10-instance subset",
    "pilot patch limitation": "Final repaired patch files are not fully recoverable",
    "retrospective cost limitation": "retrospective metadata",
    "cost caveat": "where reconstructable",
}

for item, term in limitations.items():
    add("limitations", item, "PASS" if term.lower() in text.lower() else "WARN", f"searched term: {term}")

# References
bib = OUT / "references.bib"
if bib.exists():
    bib_text = bib.read_text(encoding="utf-8", errors="replace")
    entries = len(re.findall(r"@\w+\{", bib_text))
    add("references", "bib entries", "PASS" if entries >= 7 else "WARN", f"entries={entries}")
else:
    add("references", "bib entries", "FAIL", "references.bib missing")

# ZIP integrity
if zip_path.exists():
    try:
        with zipfile.ZipFile(zip_path, "r") as z:
            bad = z.testzip()
            count = len(z.namelist())
        add("zip", "integrity", "PASS" if bad is None else "FAIL", f"files={count}, bad={bad}")
    except Exception as e:
        add("zip", "integrity", "FAIL", str(e))
else:
    add("zip", "integrity", "FAIL", "zip missing")

# Title caution
if "Cost-Aware Reliability Evaluation" in text:
    add(
        "title_caution",
        "cost-aware title",
        "WARN",
        "Exact cost metadata is retrospective/incomplete. Safer title may be 'Provenance-Aware and Artifact-Aware Reliability Evaluation...'"
    )
else:
    add("title_caution", "cost-aware title", "PASS", "cost-aware not in combined title")

# Write CSV
with audit_csv.open("w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=["category", "item", "status", "note"])
    writer.writeheader()
    writer.writerows(checks)

pass_n = sum(1 for x in checks if x["status"] == "PASS")
warn_n = sum(1 for x in checks if x["status"] == "WARN")
fail_n = sum(1 for x in checks if x["status"] == "FAIL")

lines = []
lines.append("# Final Q1 Paper Gap Audit v2")
lines.append("")
lines.append(f"Generated: {datetime.now().isoformat(timespec='seconds')}")
lines.append("")
lines.append("## Summary")
lines.append("")
lines.append(f"- PASS: {pass_n}")
lines.append(f"- WARN: {warn_n}")
lines.append(f"- FAIL: {fail_n}")
lines.append("")
if fail_n == 0:
    lines.append("Verdict: STRUCTURALLY READY DRAFT. Remaining issues are polishing-level unless the target journal requires extra experiments.")
else:
    lines.append("Verdict: NOT READY. Fix FAIL items first.")
lines.append("")
lines.append("## Main remaining recommendations")
lines.append("")
lines.append("1. Consider softening the title from `Cost-Aware` to `Provenance-Aware and Artifact-Aware` unless exact cost data is later reconstructed.")
lines.append("2. Add journal-template formatting after selecting the target journal.")
lines.append("3. Add a figure showing A0 → A1 → A2 workflow/provenance if space allows.")
lines.append("4. Optional strengthening: add a second model or agentless-style baseline if time remains.")
lines.append("")
lines.append("## Detailed checks")
lines.append("")
for x in checks:
    lines.append(f"- [{x['status']}] **{x['category']}** / `{x['item']}`: {x['note']}")

audit_md.write_text("\n".join(lines) + "\n", encoding="utf-8")

# Copy audit into package
shutil.copy2(audit_md, AUDIT / audit_md.name)
shutil.copy2(audit_csv, AUDIT / audit_csv.name)

# Rebuild package checksum + ZIP
def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

checksum_lines = []
for p in sorted(PKG.rglob("*")):
    if p.is_file() and p.name != "SHA256SUMS.txt":
        checksum_lines.append(f"{sha256(p)}  {p.relative_to(PKG)}")

(PKG / "SHA256SUMS.txt").write_text("\n".join(checksum_lines) + "\n", encoding="utf-8")

if zip_path.exists():
    zip_path.unlink()

with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as z:
    for p in sorted(PKG.rglob("*")):
        if p.is_file():
            z.write(p, p.relative_to(PKG.parent))

print("DONE")
print("Audit MD:", audit_md)
print("Audit CSV:", audit_csv)
print("PASS:", pass_n, "WARN:", warn_n, "FAIL:", fail_n)
print("ZIP:", zip_path)
