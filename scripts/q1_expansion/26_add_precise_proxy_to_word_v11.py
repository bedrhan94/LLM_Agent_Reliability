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
OUT = ROOT / "outputs" / "20_q1_manuscript"
PKG = ROOT / "outputs" / "21_q1_submission_package"
TEXT = PKG / "manuscript_text"
TABLES_SRC = ROOT / "outputs" / "19_q1_final_tables"
STRENGTH = ROOT / "outputs" / "22_q1_strengthening"
PKG_TABLES = PKG / "tables"
PKG_AUDIT = PKG / "audit_reports"

TEXT.mkdir(parents=True, exist_ok=True)
PKG_TABLES.mkdir(parents=True, exist_ok=True)
PKG_AUDIT.mkdir(parents=True, exist_ok=True)

SAFE_TITLE = "Provenance-Aware and Artifact-Aware Reliability Evaluation of LLM Software-Repair Agents"
SAFE_SUBTITLE = "From Single-Shot Prompting to Failure-Guided Human-in-the-Loop Repair"

precise_proxy = STRENGTH / "a2_retrospective_budget_artifact_proxy_PRECISE.csv"
precise_summary = STRENGTH / "a2_retrospective_budget_artifact_proxy_PRECISE_summary.csv"
precise_report = STRENGTH / "a2_retrospective_budget_artifact_proxy_PRECISE_report.md"
precise_debug = STRENGTH / "a2_retrospective_budget_artifact_proxy_PRECISE_debug_suspect_matches.csv"

for p in [precise_proxy, precise_summary, precise_report, precise_debug]:
    if not p.exists():
        raise FileNotFoundError(p)

# Copy strengthening artifacts into package
shutil.copy2(precise_proxy, PKG_TABLES / precise_proxy.name)
shutil.copy2(precise_summary, PKG_TABLES / precise_summary.name)
shutil.copy2(precise_report, PKG_AUDIT / precise_report.name)
shutil.copy2(precise_debug, PKG_AUDIT / precise_debug.name)

# Convert precise summary into manuscript table
table20 = TABLES_SRC / "table_20_a2_precise_artifact_proxy_summary.csv"
rows = []
with precise_summary.open("r", encoding="utf-8", errors="replace", newline="") as f:
    reader = csv.DictReader(f)
    for r in reader:
        rows.append(r)

with table20.open("w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["metric", "value", "interpretation_boundary"])
    w.writeheader()
    for r in rows:
        metric = r["metric"]
        boundary = "strict artifact-proxy metric; not exact iteration/time/token cost"
        if metric == "suspect_cross_instance_matches":
            boundary = "quality-control metric; 0 indicates no detected cross-instance contamination"
        if metric == "total_a2_rows":
            boundary = "A2 target rows in merged verified table"
        w.writerow({
            "metric": metric,
            "value": r["value"],
            "interpretation_boundary": boundary
        })

shutil.copy2(table20, PKG_TABLES / table20.name)

# Manuscript strengthening section
section_path = OUT / "retrospective_artifact_proxy_strengthening.md"
section_text = """# Retrospective Artifact-Proxy Strengthening

To further inspect A2 evidence without fabricating unavailable budget data, we performed a strict filename/path-based artifact-proxy scan over the retrospective artifact tree. The scan used exact SWE-bench instance identifiers and did not use generic repository-level tokens, preventing cross-instance contamination. The precise scan found filename-matched artifacts for all 50 A2 rows, including patch/diff, evaluation/status, trajectory, and prediction artifacts. No cross-instance suspect matches were detected.

These results strengthen the artifact-availability claim, but they do not reconstruct exact repair iterations. Patch/diff counts, trajectory counts, and artifact modification-time spans are treated only as retrospective evidence-density proxies. They are not interpreted as human-time, token cost, API cost, or exact number of repair attempts. Therefore, the manuscript continues to report exact A2 budget metadata as unavailable unless a prospective logged re-run is performed.

The resulting proxy summary is included as an additional table. It should be interpreted as evidence that the retrospective artifact tree contains strict per-instance support, not as evidence that the number of patch files equals the number of human or model repair attempts.
"""
section_path.write_text(section_text, encoding="utf-8")
shutil.copy2(section_path, TEXT / section_path.name)

# Rebuild combined manuscript
combined_cited = OUT / "full_manuscript_draft_combined_cited.md"
parts = [
    OUT / "abstract_contributions_rqs.md",
    OUT / "introduction_cited.md",
    OUT / "related_work_literature_positioning_cited.md",
    OUT / "methodology_experimental_design_cited.md",
    OUT / "reviewer_mitigation_sections.md",
    section_path,
    OUT / "results_threats_artifact_text.md",
    OUT / "figure_captions.md",
    OUT / "references_formatted.md",
]

combined = []
combined.append(f"# {SAFE_TITLE}")
combined.append("")
combined.append("## Full Draft with Reviewer Mitigation and Precise Artifact Proxy")
combined.append("")
for p in parts:
    if p.exists():
        combined.append(f"\n<!-- SOURCE: {p.name} -->\n")
        combined.append(p.read_text(encoding="utf-8", errors="replace"))
        combined.append("\n")

combined_cited.write_text("\n".join(combined), encoding="utf-8")
shutil.copy2(combined_cited, TEXT / combined_cited.name)

# Build Word v11
docx_path = OUT / "LLM_Agent_Reliability_Q1_Manuscript_Draft_v11_Strengthened_Proxy.docx"
fig_path = OUT / "figure_1_a0_a1_a2_workflow_provenance.png"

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
        doc.add_paragraph("Header-only template table; no fabricated row-level data are included.")
        return
    cols = list(rows[0].keys())
    table = doc.add_table(rows=1, cols=len(cols))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    for i, c in enumerate(cols):
        table.rows[0].cells[i].text = c
        table.rows[0].cells[i].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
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

if fig_path.exists():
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
    OUT / "reviewer_mitigation_sections.md",
    section_path,
    OUT / "results_threats_artifact_text.md",
    OUT / "references_formatted.md",
]:
    if pth.exists():
        add_md_text(doc, pth)
        doc.add_page_break()

doc.add_heading("Manuscript Tables", level=1)

tables = [
    ("Table 1. Main A0/A1/A2 Results", TABLES_SRC / "table_12_manuscript_main_a0_a1_a2_results.csv"),
    ("Table 2. A2 Provenance Summary", TABLES_SRC / "table_13_a2_provenance_summary.csv"),
    ("Table 3. A2 Repository Distribution", TABLES_SRC / "table_14_a2_repo_distribution.csv"),
    ("Table 4. A2 Patch Provenance Status", TABLES_SRC / "table_15_a2_patch_provenance_status.csv"),
    ("Table 5. Paired A1 vs A2 Exact Analysis", TABLES_SRC / "table_16_paired_a1_a2_exact_analysis.csv"),
    ("Table 6. A2 Budget Metadata Availability", TABLES_SRC / "table_17_a2_budget_metadata_availability.csv"),
    ("Table 7. HITL Intervention Typology Without Fabricated Counts", TABLES_SRC / "table_18_hitl_intervention_typology_no_counts.csv"),
    ("Table 8. A2 Budgeted Re-run Logging Template", TABLES_SRC / "table_19_a2_budgeted_rerun_logging_template.csv"),
    ("Table 9. A2 Precise Retrospective Artifact-Proxy Summary", table20),
]

for title_text, table_path in tables:
    add_csv_table(doc, title_text, table_path)

doc.save(docx_path)

# Audit note
audit_path = OUT / "precise_artifact_proxy_no_overclaim_audit.md"
audit_path.write_text("""# Precise Artifact Proxy No-Overclaim Audit

## Added

- Strict instance-id based artifact-proxy scan.
- Cross-instance suspect match check.
- Table 9 with precise artifact proxy summary.
- Manuscript section clarifying that proxy counts are not exact iteration counts.

## Boundary

The precise proxy strengthens artifact availability evidence but does not solve the missing human-time, token-cost, or exact attempt-count limitation. These remain prospective logging requirements.
""", encoding="utf-8")
shutil.copy2(audit_path, PKG_AUDIT / audit_path.name)

# README + checksum + ZIP
readme_path = PKG / "README.md"
readme = readme_path.read_text(encoding="utf-8", errors="replace") if readme_path.exists() else "# Q1 Submission Package\n"

if "precise artifact-proxy strengthening" not in readme.lower():
    readme += "\n## Precise artifact-proxy strengthening added\n\n"
    readme += "- `manuscript_text/retrospective_artifact_proxy_strengthening.md`\n"
    readme += "- `tables/table_20_a2_precise_artifact_proxy_summary.csv`\n"
    readme += "- `tables/a2_retrospective_budget_artifact_proxy_PRECISE.csv`\n"
    readme += "- `audit_reports/a2_retrospective_budget_artifact_proxy_PRECISE_report.md`\n"
    readme += "- `audit_reports/precise_artifact_proxy_no_overclaim_audit.md`\n"

readme += f"\nUpdated with v11 precise proxy strengthening: {datetime.now().isoformat(timespec='seconds')}\n"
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
print("Word v11:", docx_path)
print("Section:", section_path)
print("Table 20:", table20)
print("ZIP:", zip_path)
