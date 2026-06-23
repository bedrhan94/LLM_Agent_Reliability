from pathlib import Path
import csv
import shutil
import zipfile
import hashlib
from datetime import datetime

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT

ROOT = Path.cwd()
OUT = ROOT / "outputs" / "20_q1_manuscript"
PKG = ROOT / "outputs" / "21_q1_submission_package"
TEXT = PKG / "manuscript_text"
FIGS = PKG / "figures"
AUDIT = PKG / "audit_reports"
TABLES_SRC = ROOT / "outputs" / "19_q1_final_tables"

TEXT.mkdir(parents=True, exist_ok=True)
FIGS.mkdir(parents=True, exist_ok=True)
AUDIT.mkdir(parents=True, exist_ok=True)

SAFE_TITLE = "Provenance-Aware and Artifact-Aware Reliability Evaluation of LLM Software-Repair Agents"
SAFE_SUBTITLE = "From Single-Shot Prompting to Failure-Guided Human-in-the-Loop Repair"

fig_path = OUT / "figure_1_a0_a1_a2_workflow_provenance.png"

# ------------------------------------------------------------
# 1) Create workflow/provenance figure
# ------------------------------------------------------------
fig, ax = plt.subplots(figsize=(13, 7))
ax.set_xlim(0, 13)
ax.set_ylim(0, 7)
ax.axis("off")

def box(x, y, w, h, text, fontsize=10):
    patch = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.03,rounding_size=0.08",
        linewidth=1.5,
        facecolor="white",
        edgecolor="black"
    )
    ax.add_patch(patch)
    ax.text(x + w/2, y + h/2, text, ha="center", va="center", fontsize=fontsize, wrap=True)

def arrow(x1, y1, x2, y2):
    arr = FancyArrowPatch(
        (x1, y1), (x2, y2),
        arrowstyle="->",
        mutation_scale=14,
        linewidth=1.3,
        color="black"
    )
    ax.add_patch(arr)

box(0.6, 5.2, 2.8, 1.0, "A0\nClean autonomous diagnostic\n0/10 resolved\n10-instance subset")
box(0.6, 3.3, 2.8, 1.0, "A1\nHuman-engineered\nsingle-shot prompt\n1/50 resolved")
box(0.6, 1.4, 2.8, 1.0, "A2\nFailure-guided HITL repair\n50/50 resolved\nnot model-only autonomy")

box(4.7, 4.25, 2.8, 1.0, "Reliability comparison\nResolved rate +\nartifact evidence +\ninterpretation boundary")
box(8.6, 4.9, 3.2, 1.0, "Pilot20 block\n20 resolved\nresolved evaluation reports\npatch files incomplete")
box(8.6, 3.35, 3.2, 1.0, "Expanded30 E3 block\n30 resolved\npatch-level artifacts\nresolved evaluation evidence")
box(8.6, 1.8, 3.2, 1.0, "Reporting rule\nDo not report A2 as\nautonomous model score")

arrow(3.4, 5.7, 4.7, 4.8)
arrow(3.4, 3.8, 4.7, 4.75)
arrow(3.4, 1.9, 4.7, 4.65)

arrow(7.5, 4.75, 8.6, 5.4)
arrow(7.5, 4.75, 8.6, 3.85)
arrow(7.5, 4.75, 8.6, 2.3)

ax.text(
    6.5, 6.65,
    "Figure 1. Evaluation design and A2 provenance separation",
    ha="center",
    va="center",
    fontsize=14,
    fontweight="bold"
)

ax.text(
    6.5, 0.45,
    "The key contribution is not a new autonomous repair score; it is a provenance-aware reliability evaluation separating autonomous, single-shot, and guided repair conditions.",
    ha="center",
    va="center",
    fontsize=10
)

plt.tight_layout()
fig.savefig(fig_path, dpi=300, bbox_inches="tight")
plt.close(fig)

shutil.copy2(fig_path, FIGS / fig_path.name)

# ------------------------------------------------------------
# 2) Figure caption markdown
# ------------------------------------------------------------
caption_path = OUT / "figure_captions.md"
caption_path.write_text("""# Figure Captions

## Figure 1

Evaluation design and A2 provenance separation. A0 is reported as a 10-instance clean autonomous diagnostic subset, A1 is a 50-instance human-engineered single-shot prompting condition, and A2 is a 50-instance failure-guided human-in-the-loop repair condition. The A2 result is explicitly separated into 20 pilot manual/targeted repairs supported by resolved evaluation reports and 30 expanded E3 repairs with patch-level artifacts. This distinction prevents interpreting guided repair as model-only autonomous performance.
""", encoding="utf-8")

shutil.copy2(caption_path, TEXT / caption_path.name)

# ------------------------------------------------------------
# 3) Build Word v9 with figure
# ------------------------------------------------------------
docx_path = OUT / "LLM_Agent_Reliability_Q1_Manuscript_Draft_v9_With_Figure.docx"

parts = [
    OUT / "abstract_contributions_rqs.md",
    OUT / "introduction_cited.md",
    OUT / "related_work_literature_positioning_cited.md",
    OUT / "methodology_experimental_design_cited.md",
    OUT / "results_threats_artifact_text.md",
    OUT / "references_formatted.md",
]

def read_csv(path):
    with path.open("r", encoding="utf-8", errors="replace", newline="") as f:
        return list(csv.DictReader(f))

def add_md_text(doc, path):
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

add_md_text(doc, OUT / "abstract_contributions_rqs.md")
doc.add_page_break()

add_md_text(doc, OUT / "introduction_cited.md")
doc.add_page_break()

doc.add_heading("Figure 1. Evaluation design and A2 provenance separation", level=1)
doc.add_picture(str(fig_path), width=Inches(6.7))
cap = doc.add_paragraph()
cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
cap.add_run("Figure 1. Evaluation design and A2 provenance separation. ").bold = True
cap.add_run("A2 is explicitly reported as guided human-in-the-loop repair with two provenance blocks rather than as model-only autonomous performance.")
doc.add_page_break()

for pth in [
    OUT / "related_work_literature_positioning_cited.md",
    OUT / "methodology_experimental_design_cited.md",
    OUT / "results_threats_artifact_text.md",
    OUT / "references_formatted.md",
]:
    add_md_text(doc, pth)
    doc.add_page_break()

doc.add_heading("Manuscript Tables", level=1)
add_csv_table(doc, "Table 1. Main A0/A1/A2 Results", TABLES_SRC / "table_12_manuscript_main_a0_a1_a2_results.csv")
add_csv_table(doc, "Table 2. A2 Provenance Summary", TABLES_SRC / "table_13_a2_provenance_summary.csv")
add_csv_table(doc, "Table 3. A2 Repository Distribution", TABLES_SRC / "table_14_a2_repo_distribution.csv")
add_csv_table(doc, "Table 4. A2 Patch Provenance Status", TABLES_SRC / "table_15_a2_patch_provenance_status.csv")

doc.save(docx_path)

# ------------------------------------------------------------
# 4) Update README, checksums, ZIP
# ------------------------------------------------------------
readme_path = PKG / "README.md"
readme = readme_path.read_text(encoding="utf-8", errors="replace") if readme_path.exists() else "# Q1 Submission Package\n"

if "workflow/provenance figure" not in readme:
    readme += "\n## Workflow/provenance figure added\n\n"
    readme += "- `figures/figure_1_a0_a1_a2_workflow_provenance.png`\n"
    readme += "- `manuscript_text/figure_captions.md`\n"

readme += f"\nUpdated with workflow figure: {datetime.now().isoformat(timespec='seconds')}\n"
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
print("Figure:", fig_path)
print("Word v9:", docx_path)
print("ZIP:", zip_path)
