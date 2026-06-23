from pathlib import Path
import csv
import math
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
FIGS = PKG / "figures"
AUDIT = PKG / "audit_reports"

TEXT.mkdir(parents=True, exist_ok=True)
FIGS.mkdir(parents=True, exist_ok=True)
AUDIT.mkdir(parents=True, exist_ok=True)
TABLES_SRC.mkdir(parents=True, exist_ok=True)

SAFE_TITLE = "Provenance-Aware and Artifact-Aware Reliability Evaluation of LLM Software-Repair Agents"
SAFE_SUBTITLE = "From Single-Shot Prompting to Failure-Guided Human-in-the-Loop Repair"

# ---------------------------------------------------------------------
# 1) Paired A1 vs A2 analysis table: real observed counts only
# ---------------------------------------------------------------------
paired_table = TABLES_SRC / "table_16_paired_a1_a2_exact_analysis.csv"

# Observed from final comparison:
# A1 resolved = 1/50
# A2 resolved = 50/50
# Therefore paired table:
# A1 success & A2 success = 1
# A1 success & A2 fail = 0
# A1 fail & A2 success = 49
# A1 fail & A2 fail = 0
a1_success_a2_success = 1
a1_success_a2_fail = 0
a1_fail_a2_success = 49
a1_fail_a2_fail = 0

discordant = a1_success_a2_fail + a1_fail_a2_success
exact_two_sided_p = 2 * (0.5 ** discordant) if discordant > 0 else 1.0
risk_difference = (50/50) - (1/50)

with paired_table.open("w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=[
        "comparison",
        "a1_success_a2_success",
        "a1_success_a2_fail",
        "a1_fail_a2_success",
        "a1_fail_a2_fail",
        "discordant_pairs",
        "exact_paired_binomial_p_value",
        "risk_difference_a2_minus_a1",
        "interpretation"
    ])
    w.writeheader()
    w.writerow({
        "comparison": "A1 vs A2 on same 50 target instances",
        "a1_success_a2_success": a1_success_a2_success,
        "a1_success_a2_fail": a1_success_a2_fail,
        "a1_fail_a2_success": a1_fail_a2_success,
        "a1_fail_a2_fail": a1_fail_a2_fail,
        "discordant_pairs": discordant,
        "exact_paired_binomial_p_value": f"{exact_two_sided_p:.6e}",
        "risk_difference_a2_minus_a1": f"{risk_difference:.2f}",
        "interpretation": "Paired exact analysis is statistically significant, but the result must be interpreted as single-shot prompting versus guided HITL repair rather than a fair autonomous-agent comparison."
    })

# ---------------------------------------------------------------------
# 2) A2 budget metadata availability table: no fabricated values
# ---------------------------------------------------------------------
budget_table = TABLES_SRC / "table_17_a2_budget_metadata_availability.csv"

a2_clean = ROOT / "outputs" / "18_q1_costed_hitl" / "a2_costed_iteration_log_MERGED_50_VERIFIED_CLEAN_PATCH_PROVENANCE.csv"
a2_prov_summary = TABLES_SRC / "table_13_a2_provenance_summary.csv"
patch_prov_status = TABLES_SRC / "table_15_a2_patch_provenance_status.csv"

rows = [
    {
        "metadata_item": "Resolved status per instance",
        "availability": "available",
        "current_value_or_note": "50/50 resolved according to verified merged A2 evidence table",
        "reported_as_numeric_result": "yes"
    },
    {
        "metadata_item": "A2 provenance block",
        "availability": "available",
        "current_value_or_note": "20 pilot manual/targeted evaluation-report rows + 30 expanded E3 patch-level rows",
        "reported_as_numeric_result": "yes"
    },
    {
        "metadata_item": "Patch-level repaired artifact",
        "availability": "partially available",
        "current_value_or_note": "30/50 expanded E3 rows have patch-level artifacts; 20/50 pilot rows have resolved evaluation evidence without fully recoverable repaired patch files",
        "reported_as_numeric_result": "yes"
    },
    {
        "metadata_item": "Exact per-instance iteration count",
        "availability": "not reconstructable from current retrospective artifacts",
        "current_value_or_note": "Do not report numeric iteration distribution unless manually reconstructed from logs.",
        "reported_as_numeric_result": "no"
    },
    {
        "metadata_item": "Exact human time per instance",
        "availability": "not reconstructable from current retrospective artifacts",
        "current_value_or_note": "Do not report human-minute estimates without original time logs.",
        "reported_as_numeric_result": "no"
    },
    {
        "metadata_item": "Exact token usage / API cost",
        "availability": "not reconstructable from current retrospective artifacts",
        "current_value_or_note": "Local model use and retrospective artifacts do not provide reliable token/cost accounting.",
        "reported_as_numeric_result": "no"
    },
    {
        "metadata_item": "Patch authorship split: model vs human vs mixed",
        "availability": "not reliably reconstructable for all 50 rows",
        "current_value_or_note": "Report A2 as guided HITL repair. Do not claim model-only patch authorship.",
        "reported_as_numeric_result": "no"
    },
]

with budget_table.open("w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=[
        "metadata_item",
        "availability",
        "current_value_or_note",
        "reported_as_numeric_result"
    ])
    w.writeheader()
    w.writerows(rows)

# ---------------------------------------------------------------------
# 3) HITL intervention typology: protocol definitions, not fake counts
# ---------------------------------------------------------------------
typology_table = TABLES_SRC / "table_18_hitl_intervention_typology_no_counts.csv"

typology_rows = [
    {
        "intervention_type": "failure_inspection",
        "operational_definition": "Human inspects failed test output, traceback, evaluation report, or model trajectory to identify the likely failure mode.",
        "allowed_in_a2": "yes",
        "numeric_count_available": "no"
    },
    {
        "intervention_type": "localization_guidance",
        "operational_definition": "Human narrows the suspected file/function/behavioral area to guide subsequent repair.",
        "allowed_in_a2": "yes",
        "numeric_count_available": "no"
    },
    {
        "intervention_type": "prompt_refinement",
        "operational_definition": "Human creates or revises the next model instruction using observed failure evidence.",
        "allowed_in_a2": "yes",
        "numeric_count_available": "no"
    },
    {
        "intervention_type": "targeted_patch_construction",
        "operational_definition": "Human and/or model output is used to construct a candidate patch targeted at the observed failure.",
        "allowed_in_a2": "yes",
        "numeric_count_available": "not reliably separable for all 50 rows"
    },
    {
        "intervention_type": "validation_and_submission",
        "operational_definition": "Candidate patch is validated through available tests and SWE-bench evaluation; resolved evidence is recorded.",
        "allowed_in_a2": "yes",
        "numeric_count_available": "yes for final resolved status, no for full attempt sequence"
    },
]

with typology_table.open("w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=[
        "intervention_type",
        "operational_definition",
        "allowed_in_a2",
        "numeric_count_available"
    ])
    w.writeheader()
    w.writerows(typology_rows)

# ---------------------------------------------------------------------
# 4) Future/re-run logging template: empty by design
# ---------------------------------------------------------------------
template_table = TABLES_SRC / "table_19_a2_budgeted_rerun_logging_template.csv"

with template_table.open("w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=[
        "instance_id",
        "repository",
        "attempt_index",
        "intervention_type",
        "patch_author_source",
        "human_minutes",
        "model_name",
        "temperature",
        "seed",
        "prompt_tokens",
        "completion_tokens",
        "local_test_result",
        "swebench_resolved",
        "notes"
    ])
    w.writeheader()

# ---------------------------------------------------------------------
# 5) Reviewer mitigation text section
# ---------------------------------------------------------------------
mitigation_path = OUT / "reviewer_mitigation_sections.md"

mitigation_text = f"""# Reviewer-Driven Methodological Strengthening

## A2 Design Boundary and Tautological Success Risk

The A2 condition should not be interpreted as a fair autonomous-agent comparison against A1. A1 is a single-shot prompting condition, whereas A2 is a failure-guided human-in-the-loop repair condition. Therefore, the central contrast is not simply "which condition is better", but how much additional reliability can be obtained when failure inspection, targeted intervention, and validation are allowed.

This creates a tautological success risk if A2 is treated as an unbounded "try until success" procedure. To avoid this interpretation, the present manuscript reports A2 as a guided repair upper-bound condition rather than as model-only capability. The current retrospective artifact set supports final resolved status, provenance block assignment, and patch-artifact availability, but it does not reliably reconstruct exact per-instance iteration counts, human time, token usage, or attempt-level cost for all 50 instances. No such values are invented in this manuscript.

The scientifically relevant next measurement is therefore the A2 budget profile: how many instances are solved within a small number of iterations, how many require repeated intervention, and which failure modes require the most human effort. The artifact package now includes a budget logging template for a future or repeated A2 run.

## A2 Human-in-the-Loop Protocol

The A2 condition is defined as a guided repair workflow with the following permitted human interventions:

- failure inspection: examining failed tests, traceback messages, evaluation reports, or model trajectories;
- localization guidance: narrowing the suspected repository area, file, function, or behavioral mechanism;
- prompt refinement: constructing a revised model instruction from observed failure evidence;
- targeted patch construction: constructing or revising a candidate patch using model output, human reasoning, or both;
- validation and submission: running available tests and SWE-bench evaluation, then recording resolved evidence.

Because the current study is retrospective, row-level separation of patch authorship into model-only, human-only, or mixed is not reliably reconstructable for all 50 A2 rows. Consequently, A2 is not reported as model-only repair. It is reported as validated human-in-the-loop repair. This limitation is central to the interpretation of the result.

If the study is repeated prospectively, each A2 attempt should log attempt index, intervention type, patch author source, human minutes, model name, temperature, seed, token usage, local test result, and final SWE-bench result.

## Paired A1 versus A2 Statistical Analysis

A1 and A2 are evaluated on the same 50 target instances; therefore, the comparison is paired. The appropriate inferential framing is an exact paired binomial or McNemar-style analysis over discordant pairs, not an independent-samples Fisher exact test.

The observed paired table is:

- A1 success and A2 success: 1
- A1 success and A2 failure: 0
- A1 failure and A2 success: 49
- A1 failure and A2 failure: 0

The discordant-pair count is 49. Under a two-sided exact paired binomial test with null probability 0.5, the p-value is {exact_two_sided_p:.6e}. This confirms a large difference between A1 and A2, but the result is scientifically interpreted with caution because the conditions differ in intervention budget and stopping procedure. The main contribution is therefore not the p-value itself, but the artifact-aware distinction between single-shot prompting and guided repair.

## Single-Model and Single-Run Boundary

The reported results are based on the local experimental setting used in this artifact package, including a small open-weight model configuration and the available prompting/repair workflow. Claims should therefore be restricted to this setting. The results should not be generalized to all LLM agents, larger frontier models, or all SWE-bench systems without additional experiments.

A stronger prospective study would repeat A1 across multiple stochastic runs, report temperature and seed settings, and include at least one additional model or agent scaffold.

## Target-Set and A0 Subset Boundary

The study uses a 50-instance SWE-bench Lite target set for A1 and A2. A0 is reported only as a clean 10-instance autonomous diagnostic subset because the broader autonomous-run artifacts were partial, audit-style, or not clean enough for the same reporting standard. This prevents overclaiming a full 50-instance autonomous baseline where clean evidence is not available.

This design choice should be treated as a limitation and not hidden. A future repeat should run A0 on the full 50 target set using the same artifact logging standard as A1 and A2.

## Practical Interpretation

The current manuscript should therefore be read as a provenance-aware and artifact-aware reliability analysis. The strongest publishable finding is not that an unbounded guided process reaches 50/50. The stronger finding is that single-shot prompting fails primarily through identifiable failure modes, while guided repair can recover those failures when human inspection, targeted intervention, and validation are allowed. The next scientific contribution is to quantify the cost and iteration profile of that recovery process.
"""

mitigation_path.write_text(mitigation_text, encoding="utf-8")
shutil.copy2(mitigation_path, TEXT / mitigation_path.name)

# Copy new tables to package tables
pkg_tables = PKG / "tables"
pkg_tables.mkdir(parents=True, exist_ok=True)
for p in [paired_table, budget_table, typology_table, template_table]:
    shutil.copy2(p, pkg_tables / p.name)

# ---------------------------------------------------------------------
# 6) Rebuild combined cited manuscript with mitigation section
# ---------------------------------------------------------------------
combined_cited = OUT / "full_manuscript_draft_combined_cited.md"

parts = [
    OUT / "abstract_contributions_rqs.md",
    OUT / "introduction_cited.md",
    OUT / "related_work_literature_positioning_cited.md",
    OUT / "methodology_experimental_design_cited.md",
    mitigation_path,
    OUT / "results_threats_artifact_text.md",
    OUT / "figure_captions.md",
    OUT / "references_formatted.md",
]

combined = []
combined.append(f"# {SAFE_TITLE}")
combined.append("")
combined.append("## Full Draft with Reviewer Mitigation Section")
combined.append("")

for p in parts:
    if p.exists():
        combined.append(f"\\n<!-- SOURCE: {p.name} -->\\n")
        combined.append(p.read_text(encoding="utf-8", errors="replace"))
        combined.append("\\n")

combined_cited.write_text("\\n".join(combined), encoding="utf-8")
shutil.copy2(combined_cited, TEXT / combined_cited.name)

# ---------------------------------------------------------------------
# 7) Build Word v10 with mitigation and figure
# ---------------------------------------------------------------------
docx_path = OUT / "LLM_Agent_Reliability_Q1_Manuscript_Draft_v10_Reviewer_Mitigated.docx"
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
    mitigation_path,
    OUT / "results_threats_artifact_text.md",
    OUT / "references_formatted.md",
]:
    if pth.exists():
        add_md_text(doc, pth)
        doc.add_page_break()

doc.add_heading("Manuscript Tables", level=1)

for title_text, table_path in [
    ("Table 1. Main A0/A1/A2 Results", TABLES_SRC / "table_12_manuscript_main_a0_a1_a2_results.csv"),
    ("Table 2. A2 Provenance Summary", TABLES_SRC / "table_13_a2_provenance_summary.csv"),
    ("Table 3. A2 Repository Distribution", TABLES_SRC / "table_14_a2_repo_distribution.csv"),
    ("Table 4. A2 Patch Provenance Status", TABLES_SRC / "table_15_a2_patch_provenance_status.csv"),
    ("Table 5. Paired A1 vs A2 Exact Analysis", paired_table),
    ("Table 6. A2 Budget Metadata Availability", budget_table),
    ("Table 7. HITL Intervention Typology Without Fabricated Counts", typology_table),
    ("Table 8. A2 Budgeted Re-run Logging Template", template_table),
]:
    add_csv_table(doc, title_text, table_path)

doc.save(docx_path)

# ---------------------------------------------------------------------
# 8) Build reviewer mitigation audit
# ---------------------------------------------------------------------
audit_path = OUT / "reviewer_mitigation_no_fabrication_audit.md"

audit_lines = []
audit_lines.append("# Reviewer Mitigation and No-Fabrication Audit")
audit_lines.append("")
audit_lines.append(f"Generated: {datetime.now().isoformat(timespec='seconds')}")
audit_lines.append("")
audit_lines.append("## What was added")
audit_lines.append("")
audit_lines.append("- A2 tautological-success risk is explicitly acknowledged.")
audit_lines.append("- A2 is reframed as guided HITL repair, not model-only capability.")
audit_lines.append("- Paired A1-vs-A2 analysis replaces independent Fisher-style framing.")
audit_lines.append("- A2 budget metadata availability table is added.")
audit_lines.append("- HITL intervention typology is added without fabricated counts.")
audit_lines.append("- Empty budgeted re-run logging template is added for prospective collection.")
audit_lines.append("")
audit_lines.append("## No-fabrication policy")
audit_lines.append("")
audit_lines.append("- Exact per-instance iteration counts were not invented.")
audit_lines.append("- Exact human-time values were not invented.")
audit_lines.append("- Exact token/cost values were not invented.")
audit_lines.append("- Patch authorship split was not invented.")
audit_lines.append("- Unknown retrospective metadata is labeled as not reconstructable.")
audit_lines.append("")
audit_lines.append("## Main remaining scientific work")
audit_lines.append("")
audit_lines.append("- A prospective budgeted A2 re-run would be needed to report real iteration/time/cost distributions.")
audit_lines.append("- A repeated A1 run or second model would strengthen the generality of the findings.")
audit_lines.append("- The final journal version should convert citation markers to the journal style.")

audit_path.write_text("\n".join(audit_lines) + "\n", encoding="utf-8")
shutil.copy2(audit_path, AUDIT / audit_path.name)

# ---------------------------------------------------------------------
# 9) README, checksums, ZIP
# ---------------------------------------------------------------------
readme_path = PKG / "README.md"
readme = readme_path.read_text(encoding="utf-8", errors="replace") if readme_path.exists() else "# Q1 Submission Package\n"

if "reviewer mitigation" not in readme.lower():
    readme += "\n## Reviewer mitigation section added\n\n"
    readme += "- `manuscript_text/reviewer_mitigation_sections.md`\n"
    readme += "- `tables/table_16_paired_a1_a2_exact_analysis.csv`\n"
    readme += "- `tables/table_17_a2_budget_metadata_availability.csv`\n"
    readme += "- `tables/table_18_hitl_intervention_typology_no_counts.csv`\n"
    readme += "- `tables/table_19_a2_budgeted_rerun_logging_template.csv`\n"
    readme += "- `audit_reports/reviewer_mitigation_no_fabrication_audit.md`\n"

readme += f"\nUpdated with reviewer mitigation v10: {datetime.now().isoformat(timespec='seconds')}\n"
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
print("Word v10:", docx_path)
print("Mitigation section:", mitigation_path)
print("No-fabrication audit:", audit_path)
print("Paired table:", paired_table)
print("Budget availability table:", budget_table)
print("HITL typology table:", typology_table)
print("Budget rerun template:", template_table)
print("ZIP:", zip_path)
