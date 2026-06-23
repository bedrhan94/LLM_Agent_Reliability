from pathlib import Path
import csv
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT

ROOT = Path.cwd()
OUT_DOC = ROOT / "outputs" / "20_q1_manuscript"
PKG = ROOT / "outputs" / "21_q1_submission_package"
TABLES = ROOT / "outputs" / "19_q1_final_tables"

docx_path = OUT_DOC / "LLM_Agent_Reliability_Q1_Manuscript_Draft.docx"

def read_text(path):
    return path.read_text(encoding="utf-8", errors="replace")

def read_csv(path):
    with path.open("r", encoding="utf-8", errors="replace", newline="") as f:
        return list(csv.DictReader(f))

def add_md_text(doc, path, skip_title=False):
    text = read_text(path)
    for line in text.splitlines():
        s = line.strip()
        if not s:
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

# Page setup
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

# Title page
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

# Main manuscript sections
add_md_text(doc, OUT_DOC / "abstract_contributions_rqs.md")
doc.add_page_break()

add_md_text(doc, OUT_DOC / "results_threats_artifact_text.md")
doc.add_page_break()

# Tables
doc.add_heading("Manuscript Tables", level=1)
add_csv_table(
    doc,
    "Table 1. Main A0/A1/A2 Results",
    TABLES / "table_12_manuscript_main_a0_a1_a2_results.csv"
)

add_csv_table(
    doc,
    "Table 2. A2 Provenance Summary",
    TABLES / "table_13_a2_provenance_summary.csv"
)

add_csv_table(
    doc,
    "Table 3. A2 Repository Distribution",
    TABLES / "table_14_a2_repo_distribution.csv"
)

add_csv_table(
    doc,
    "Table 4. A2 Patch Provenance Status",
    TABLES / "table_15_a2_patch_provenance_status.csv"
)

doc.add_page_break()

# Artifact note
doc.add_heading("Artifact Package Note", level=1)
readme = PKG / "README.md"
if readme.exists():
    add_md_text(doc, readme, skip_title=True)

doc.save(docx_path)

print("DONE")
print(docx_path)
