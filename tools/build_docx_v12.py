"""Convert full_manuscript_draft_v12_multimodel.md to DOCX."""
import re
from pathlib import Path
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

MD_PATH = Path("outputs/20_q1_manuscript/full_manuscript_draft_v12_multimodel.md")
OUT_PATH = Path("outputs/20_q1_manuscript/LLM_Agent_Reliability_Q1_Manuscript_Draft_v12_Multimodel.docx")

doc = Document()

# page margins
for section in doc.sections:
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1.25)
    section.right_margin = Inches(1.25)

lines = MD_PATH.read_text().splitlines()

def add_table_from_md(doc, table_lines):
    """Parse a markdown table and add as a Word table."""
    rows = []
    for line in table_lines:
        if re.match(r"\|[-| ]+\|", line):
            continue  # separator row
        cells = [c.strip() for c in line.strip("|").split("|")]
        rows.append(cells)
    if not rows:
        return
    ncols = len(rows[0])
    t = doc.add_table(rows=len(rows), cols=ncols)
    t.style = "Table Grid"
    for i, row in enumerate(rows):
        for j, cell_text in enumerate(row):
            cell = t.cell(i, j)
            cell.text = cell_text
            if i == 0:
                for run in cell.paragraphs[0].runs:
                    run.bold = True

i = 0
in_table = False
table_buf = []

while i < len(lines):
    line = lines[i]

    # detect table start
    if line.strip().startswith("|") and not in_table:
        in_table = True
        table_buf = [line]
        i += 1
        continue

    if in_table:
        if line.strip().startswith("|"):
            table_buf.append(line)
            i += 1
            continue
        else:
            add_table_from_md(doc, table_buf)
            doc.add_paragraph()
            in_table = False
            table_buf = []
            # do NOT increment i — process current line normally

    stripped = line.strip()

    if not stripped:
        i += 1
        continue

    # headings
    if stripped.startswith("# ") and not stripped.startswith("## "):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(stripped[2:])
        run.bold = True
        run.font.size = Pt(16)
    elif stripped.startswith("## "):
        p = doc.add_heading(stripped[3:], level=1)
        p.runs[0].font.size = Pt(14)
    elif stripped.startswith("### "):
        p = doc.add_heading(stripped[4:], level=2)
        p.runs[0].font.size = Pt(12)
    elif stripped.startswith("**Full Draft"):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(stripped.strip("*"))
        run.italic = True
        run.font.size = Pt(11)
    elif stripped == "---":
        doc.add_paragraph()
    elif stripped.startswith("- "):
        # bullet item (references, recommendation list)
        p = doc.add_paragraph(style="List Bullet")
        p.add_run(stripped[2:])
    else:
        # body paragraph — handle inline bold **...**
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(6)
        parts = re.split(r"(\*\*[^*]+\*\*)", stripped)
        for part in parts:
            if part.startswith("**") and part.endswith("**"):
                run = p.add_run(part[2:-2])
                run.bold = True
            else:
                p.add_run(part)

    i += 1

# flush trailing table
if in_table and table_buf:
    add_table_from_md(doc, table_buf)

OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
doc.save(OUT_PATH)
print(f"Saved: {OUT_PATH}")
print(f"Pages (approx): {len(doc.paragraphs) // 30}")
