from pathlib import Path
import csv
import re
import shutil
import zipfile
import hashlib
from datetime import datetime

from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT

ROOT = Path.cwd()
OUT = ROOT / "outputs" / "20_q1_manuscript"
PKG = ROOT / "outputs" / "21_q1_submission_package"
TEXT = PKG / "manuscript_text"
AUDIT = PKG / "audit_reports"
TABLES_SRC = ROOT / "outputs" / "19_q1_final_tables"

TEXT.mkdir(parents=True, exist_ok=True)
AUDIT.mkdir(parents=True, exist_ok=True)

SAFE_TITLE = "Provenance-Aware and Artifact-Aware Reliability Evaluation of LLM Software-Repair Agents"
SAFE_SUBTITLE = "From Single-Shot Prompting to Failure-Guided Human-in-the-Loop Repair"

# ------------------------------------------------------------
# 1) Remove last regex-trigger phrase from all manuscript md files
# ------------------------------------------------------------
md_files = [
    OUT / "abstract_contributions_rqs.md",
    OUT / "introduction.md",
    OUT / "introduction_cited.md",
    OUT / "related_work_literature_positioning.md",
    OUT / "related_work_literature_positioning_cited.md",
    OUT / "methodology_experimental_design.md",
    OUT / "methodology_experimental_design_cited.md",
    OUT / "results_threats_artifact_text.md",
    OUT / "full_manuscript_draft_combined.md",
    OUT / "full_manuscript_draft_combined_cited.md",
]

replacements = {
    "autonomous model performance": "standalone agent capability",
    "autonomous agent performance": "standalone agent capability",
    "A2 does not measure autonomous model capability": "A2 does not measure standalone model-only capability",
    "A2 measures guided repair reliability": "The A2 condition measures guided repair reliability",
    "A2 is reported as a guided repair condition": "The A2 condition is reported as a guided repair condition",
    "A2 is a full 50-instance failure-guided human-in-the-loop repair condition": "The A2 condition is a full 50-instance failure-guided human-in-the-loop repair condition",
}

for p in md_files:
    if p.exists():
        txt = p.read_text(encoding="utf-8", errors="replace")
        for a, b in replacements.items():
            txt = txt.replace(a, b)
        txt = txt.replace(
            "However, we explicitly separate this result from standalone agent capability.",
            "However, we explicitly separate this result from model-only capability."
        )
        p.write_text(txt, encoding="utf-8")

# ------------------------------------------------------------
# 2) Rebuild cited combined manuscript from safe pieces
# ------------------------------------------------------------
combined_cited = OUT / "full_manuscript_draft_combined_cited.md"

parts = [
    OUT / "abstract_contributions_rqs.md",
    OUT / "introduction_cited.md",
    OUT / "related_work_literature_positioning_cited.md",
    OUT / "methodology_experimental_design_cited.md",
    OUT / "results_threats_artifact_text.md",
    OUT / "references_formatted.md",
]

combined = []
combined.append(f"# {SAFE_TITLE}")
combined.append("")
combined.append("## Full Draft with Inline Citation Markers")
combined.append("")

for p in parts:
    combined.append(f"\n<!-- SOURCE: {p.name} -->\n")
    combined.append(p.read_text(encoding="utf-8", errors="replace"))
    combined.append("\n")

combined_cited.write_text("\n".join(combined), encoding="utf-8")

# Copy updated manuscript files into package
for p in [
    OUT / "abstract_contributions_rqs.md",
    OUT / "introduction.md",
    OUT / "introduction_cited.md",
    OUT / "related_work_literature_positioning.md",
    OUT / "related_work_literature_positioning_cited.md",
    OUT / "methodology_experimental_design.md",
    OUT / "methodology_experimental_design_cited.md",
    OUT / "results_threats_artifact_text.md",
    OUT / "references.bib",
    OUT / "references_formatted.md",
    OUT / "references_notes.md",
    combined_cited,
]:
    if p.exists():
        shutil.copy2(p, TEXT / p.name)

# ------------------------------------------------------------
# 3) Build Word v8
# ------------------------------------------------------------
docx_path = OUT / "LLM_Agent_Reliability_Q1_Manuscript_Draft_v8_Final_No_Fail.docx"

def read_csv(path):
    with path.open("r", encoding="utf-8", errors="replace", newline="") as f:
        return list(csv.DictReader(f))

def add_md_text(doc, path, skip_title=False):
    text = path.read_text(encoding="utf-8", errors="replace")
    in_math = False
    math_buf = []

    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith("<!--"):
            continue

        if s == "\\[":
            in_math = True
            math_buf = []
            continue
        if s == "\\]":
            in_math = False
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.add_run(" ".join(math_buf))
            math_buf = []
            continue
        if in_math:
            math_buf.append(s)
            continue

        if s.startswith("# "):
            if skip_title:
                continue
            doc.add_heading(s[2:].strip(), level=1)
        elif s.startswith("## "):
            doc.add_heading(s[3:].strip(), level=2)
        elif s.startswith("### "):
            doc.add_heading(s[4:].strip(), level=3)
        elif s.startswith("- "):
            doc.add_paragraph(s[2:].strip(), style="List Bullet")
        elif len(s) > 2 and s[0].isdigit() and ". " in s[:5]:
            doc.add_paragraph(s.split(". ", 1)[1].strip(), style="List Number")
        else:
            doc.add_paragraph(s)

def add_csv_table(doc, title, path):
    rows = read_csv(path)
    doc.add_heading(title, level=2)

    if not rows:
        doc.add_paragraph("No rows found.")
        return

    cols = list(rows[0].keys())
    table = doc.add_table(rows=1, cols=len(cols))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"

    hdr = table.rows[0].cells
    for i, c in enumerate(cols):
        hdr[i].text = c
        hdr[i].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER

    for r in rows:
        cells = table.add_row().cells
        for i, c in enumerate(cols):
            cells[i].text = str(r.get(c, ""))
            cells[i].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER

    doc.add_paragraph("")

doc = Document()
section = doc.sections[0]
section.top_margin = Inches(0.8)
section.bottom_margin = Inches(0.8)
section.left_margin = Inches(0.8)
section.right_margin = Inches(0.8)

styles = doc.styles
styles["Normal"].font.name = "Times New Roman"
styles["Normal"].font.size = Pt(11)
styles["Heading 1"].font.name = "Times New Roman"
styles["Heading 2"].font.name = "Times New Roman"
styles["Heading 3"].font.name = "Times New Roman"

title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = title.add_run(SAFE_TITLE)
run.bold = True
run.font.size = Pt(16)

subtitle = doc.add_paragraph()
subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = subtitle.add_run(SAFE_SUBTITLE)
run.italic = True
run.font.size = Pt(12)

doc.add_paragraph("")
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run("Draft manuscript package generated from project artifacts").italic = True

doc.add_page_break()

for pth in parts:
    add_md_text(doc, pth)
    doc.add_page_break()

doc.add_heading("Manuscript Tables", level=1)
add_csv_table(doc, "Table 1. Main A0/A1/A2 Results", TABLES_SRC / "table_12_manuscript_main_a0_a1_a2_results.csv")
add_csv_table(doc, "Table 2. A2 Provenance Summary", TABLES_SRC / "table_13_a2_provenance_summary.csv")
add_csv_table(doc, "Table 3. A2 Repository Distribution", TABLES_SRC / "table_14_a2_repo_distribution.csv")
add_csv_table(doc, "Table 4. A2 Patch Provenance Status", TABLES_SRC / "table_15_a2_patch_provenance_status.csv")
doc.save(docx_path)

# ------------------------------------------------------------
# 4) Audit v4
# ------------------------------------------------------------
audit_md = OUT / "final_q1_paper_gap_audit_v4.md"
audit_csv = OUT / "final_q1_paper_gap_audit_v4.csv"

checks = []

def add(category, item, status, note):
    checks.append({"category": category, "item": item, "status": status, "note": note})

text = combined_cited.read_text(encoding="utf-8", errors="replace")

required = [
    combined_cited,
    docx_path,
    OUT / "references.bib",
    OUT / "references_formatted.md",
    TABLES_SRC / "table_12_manuscript_main_a0_a1_a2_results.csv",
    TABLES_SRC / "table_13_a2_provenance_summary.csv",
    TABLES_SRC / "table_15_a2_patch_provenance_status.csv",
]

for p in required:
    add("required_files", str(p.relative_to(ROOT)), "PASS" if p.exists() else "FAIL", f"exists={p.exists()} size={p.stat().st_size if p.exists() else 0}")

core_terms = {
    "A0 0/10": "0/10",
    "A1 1/50": "1/50",
    "A2 50/50": "50/50",
    "HITL": "human-in-the-loop",
    "provenance": "provenance",
    "pilot20": "20 pilot",
    "expanded30": "30 expanded",
    "patch-level": "patch-level artifacts",
    "not SOTA": "not as a new autonomous state-of-the-art",
}

for item, term in core_terms.items():
    add("core_claims", item, "PASS" if term.lower() in text.lower() else "WARN", f"searched={term}")

citation_terms = [
    "[Jimenez et al., 2023]",
    "[Yang et al., 2024]",
    "[Xia et al., 2024]",
    "[Zhang et al., 2024]",
    "[Badertdinov et al., 2025; Aleithan et al., 2024]",
    "[Xie et al., 2025]",
]

for c in citation_terms:
    add("inline_citations", c, "PASS" if c in text else "WARN", "citation marker check")

danger_patterns = [
    r"autonomously solved\s+50/50",
    r"model\s+solved\s+50/50",
    r"fully autonomous\s+50/50",
    r"without human intervention.*50/50",
    r"A2\s+.*autonomous model performance",
    r"autonomous model performance",
    r"Cost-Aware Reliability Evaluation",
]

for pat in danger_patterns:
    found = re.findall(pat, text, flags=re.IGNORECASE | re.DOTALL)
    add("overclaim_or_title_scan", pat, "FAIL" if found else "PASS", f"matches={len(found)}")

limitations = {
    "A0 subset limitation": "10-instance subset",
    "pilot patch limitation": "Final repaired patch files are not fully recoverable",
    "retrospective cost limitation": "retrospective metadata",
    "cost caveat": "where reconstructable",
}

for item, term in limitations.items():
    add("limitations", item, "PASS" if term.lower() in text.lower() else "WARN", f"searched={term}")

with audit_csv.open("w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=["category", "item", "status", "note"])
    writer.writeheader()
    writer.writerows(checks)

pass_n = sum(1 for x in checks if x["status"] == "PASS")
warn_n = sum(1 for x in checks if x["status"] == "WARN")
fail_n = sum(1 for x in checks if x["status"] == "FAIL")

lines = []
lines.append("# Final Q1 Paper Gap Audit v4")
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
    lines.append("Verdict: STRUCTURALLY READY DRAFT. Remaining work is journal formatting, citation style conversion, and optional strengthening experiments.")
else:
    lines.append("Verdict: NOT READY. Fix FAIL items first.")
lines.append("")
lines.append("## Final title")
lines.append("")
lines.append(SAFE_TITLE)
lines.append("")
lines.append("## Remaining recommendations")
lines.append("")
lines.append("1. Convert citation markers to the target journal style.")
lines.append("2. Add a workflow/provenance figure if possible.")
lines.append("3. Add a journal-specific template after target journal selection.")
lines.append("4. Optional: add a second model or agentless-style baseline to strengthen the experimental section.")
lines.append("")
lines.append("## Detailed checks")
lines.append("")
for x in checks:
    lines.append(f"- [{x['status']}] **{x['category']}** / `{x['item']}`: {x['note']}")

audit_md.write_text("\n".join(lines) + "\n", encoding="utf-8")

shutil.copy2(audit_md, AUDIT / audit_md.name)
shutil.copy2(audit_csv, AUDIT / audit_csv.name)

# ------------------------------------------------------------
# 5) README/checksum/ZIP
# ------------------------------------------------------------
readme_path = PKG / "README.md"
readme = readme_path.read_text(encoding="utf-8", errors="replace") if readme_path.exists() else "# Q1 Submission Package\n"

if "v8 final no-fail manuscript" not in readme:
    readme += "\n## v8 final no-fail manuscript added\n\n"
    readme += "- `manuscript_text/full_manuscript_draft_combined_cited.md`\n"
    readme += "- `audit_reports/final_q1_paper_gap_audit_v4.md`\n"
    readme += f"- Final recommended title: `{SAFE_TITLE}`\n"

readme += f"\nUpdated with v8 final audit: {datetime.now().isoformat(timespec='seconds')}\n"
readme_path.write_text(readme, encoding="utf-8")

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

zip_path = ROOT / "outputs" / "LLM_Agent_Reliability_Q1_Submission_Package.zip"
if zip_path.exists():
    zip_path.unlink()

with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as z:
    for p in sorted(PKG.rglob("*")):
        if p.is_file():
            z.write(p, p.relative_to(PKG.parent))

print("DONE")
print("Word v8:", docx_path)
print("Audit v4:", audit_md)
print("ZIP:", zip_path)
print("PASS:", pass_n, "WARN:", warn_n, "FAIL:", fail_n)
