from pathlib import Path
import csv
import shutil
import zipfile
import hashlib
from datetime import datetime

from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT

ROOT = Path.cwd()

OUT_DOC = ROOT / "outputs" / "20_q1_manuscript"
PKG = ROOT / "outputs" / "21_q1_submission_package"
TABLES_SRC = ROOT / "outputs" / "19_q1_final_tables"

TEXT = PKG / "manuscript_text"
TEXT.mkdir(parents=True, exist_ok=True)

# ------------------------------------------------------------
# 1) Copy introduction into package
# ------------------------------------------------------------
intro_src = OUT_DOC / "introduction.md"
intro_dst = TEXT / "introduction.md"

if intro_src.exists():
    shutil.copy2(intro_src, intro_dst)
else:
    raise FileNotFoundError(intro_src)

# ------------------------------------------------------------
# 2) Build combined manuscript markdown
# ------------------------------------------------------------
combined_path = OUT_DOC / "full_manuscript_draft_combined.md"

parts = [
    OUT_DOC / "abstract_contributions_rqs.md",
    OUT_DOC / "introduction.md",
    OUT_DOC / "related_work_literature_positioning.md",
    OUT_DOC / "methodology_experimental_design.md",
    OUT_DOC / "results_threats_artifact_text.md",
    OUT_DOC / "references_formatted.md",
]

combined = []
combined.append("# Cost-Aware Reliability Evaluation of LLM Software-Repair Agents")
combined.append("")
combined.append("## Draft Manuscript Combined File")
combined.append("")

for p in parts:
    if p.exists():
        combined.append(f"\n<!-- SOURCE: {p.name} -->\n")
        combined.append(p.read_text(encoding="utf-8", errors="replace"))
        combined.append("\n")
    else:
        combined.append(f"\n<!-- MISSING: {p.name} -->\n")

combined_path.write_text("\n".join(combined), encoding="utf-8")
shutil.copy2(combined_path, TEXT / combined_path.name)

# ------------------------------------------------------------
# 3) Update README
# ------------------------------------------------------------
readme_path = PKG / "README.md"
readme = readme_path.read_text(encoding="utf-8", errors="replace") if readme_path.exists() else "# Q1 Submission Package\n"

if "introduction.md" not in readme:
    readme += "\n## Introduction and combined manuscript added\n\n"
    readme += "- `manuscript_text/introduction.md`\n"
    readme += "- `manuscript_text/full_manuscript_draft_combined.md`\n"

readme += f"\nUpdated with introduction: {datetime.now().isoformat(timespec='seconds')}\n"
readme_path.write_text(readme, encoding="utf-8")

# ------------------------------------------------------------
# 4) Recompute SHA256 and rebuild ZIP
# ------------------------------------------------------------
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

# ------------------------------------------------------------
# 5) Build Word v5 with Introduction
# ------------------------------------------------------------
docx_path = OUT_DOC / "LLM_Agent_Reliability_Q1_Manuscript_Draft_v5_With_Introduction.docx"

def read_text(path):
    return path.read_text(encoding="utf-8", errors="replace")

def read_csv(path):
    with path.open("r", encoding="utf-8", errors="replace", newline="") as f:
        return list(csv.DictReader(f))

def add_md_text(doc, path, skip_title=False):
    text = read_text(path)
    in_math = False
    math_buf = []

    for line in text.splitlines():
        s = line.strip()
        if not s:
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

def add_csv_table(doc, title, path, max_rows=None):
    rows = read_csv(path)
    doc.add_heading(title, level=2)

    if not rows:
        doc.add_paragraph("No rows found.")
        return

    if max_rows:
        rows = rows[:max_rows]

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
run = title.add_run("Cost-Aware Reliability Evaluation of LLM Software-Repair Agents")
run.bold = True
run.font.size = Pt(16)

subtitle = doc.add_paragraph()
subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = subtitle.add_run("From Single-Shot Prompting to Failure-Guided Human-in-the-Loop Repair")
run.italic = True
run.font.size = Pt(12)

doc.add_paragraph("")
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run("Draft manuscript package generated from project artifacts").italic = True

doc.add_page_break()

add_md_text(doc, OUT_DOC / "abstract_contributions_rqs.md")
doc.add_page_break()

add_md_text(doc, OUT_DOC / "introduction.md")
doc.add_page_break()

add_md_text(doc, OUT_DOC / "related_work_literature_positioning.md")
doc.add_page_break()

add_md_text(doc, OUT_DOC / "methodology_experimental_design.md")
doc.add_page_break()

add_md_text(doc, OUT_DOC / "results_threats_artifact_text.md")
doc.add_page_break()

add_md_text(doc, OUT_DOC / "references_formatted.md")
doc.add_page_break()

doc.add_heading("Manuscript Tables", level=1)

add_csv_table(
    doc,
    "Table 1. Main A0/A1/A2 Results",
    TABLES_SRC / "table_12_manuscript_main_a0_a1_a2_results.csv"
)

add_csv_table(
    doc,
    "Table 2. A2 Provenance Summary",
    TABLES_SRC / "table_13_a2_provenance_summary.csv"
)

add_csv_table(
    doc,
    "Table 3. A2 Repository Distribution",
    TABLES_SRC / "table_14_a2_repo_distribution.csv"
)

add_csv_table(
    doc,
    "Table 4. A2 Patch Provenance Status",
    TABLES_SRC / "table_15_a2_patch_provenance_status.csv"
)

doc.add_page_break()

doc.add_heading("Artifact Package Note", level=1)
if readme_path.exists():
    add_md_text(doc, readme_path, skip_title=True)

doc.save(docx_path)

print("DONE")
print("Updated ZIP:", zip_path)
print("Updated Word:", docx_path)
print("Combined manuscript:", combined_path)
print("Introduction copied to:", intro_dst)
