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
# 1) Patch abstract/contributions/RQs wording
# ------------------------------------------------------------
abstract_path = OUT / "abstract_contributions_rqs.md"
abstract = abstract_path.read_text(encoding="utf-8", errors="replace")

abstract = abstract.replace(
    "Cost-Aware Reliability Evaluation of LLM Software-Repair Agents: From Single-Shot Prompting to Failure-Guided Human-in-the-Loop Repair",
    "Provenance-Aware and Artifact-Aware Reliability Evaluation of LLM Software-Repair Agents: From Single-Shot Prompting to Failure-Guided Human-in-the-Loop Repair"
)

abstract = abstract.replace(
    "Beyond Resolved Rate: Artifact-Aware and Cost-Aware Evaluation of LLM Agents for Software Repair",
    "Beyond Resolved Rate: Artifact-Aware and Provenance-Aware Evaluation of LLM Agents for Software Repair"
)

abstract = abstract.replace(
    "This paper presents a cost-aware and artifact-aware evaluation",
    "This paper presents a provenance-aware, artifact-aware, and cost-conscious evaluation"
)

abstract = abstract.replace(
    "The key finding is not that the model autonomously solved 50/50 instances. The key finding is that autonomous and single-shot prompting were unreliable, while failure-guided human-in-the-loop repair achieved complete resolution under explicit provenance and validation.",
    "The key finding is not autonomous model completion. The key finding is that autonomous and single-shot prompting were unreliable, while failure-guided human-in-the-loop repair achieved complete resolution under explicit provenance and validation."
)

abstract_path.write_text(abstract, encoding="utf-8")

# ------------------------------------------------------------
# 2) Create safer cited Introduction
# ------------------------------------------------------------
intro_cited = OUT / "introduction_cited.md"
intro_cited.write_text("""# Introduction

Large language models are increasingly being integrated into software-engineering workflows as agents that can inspect repositories, localize bugs, edit code, and validate candidate patches. Benchmarks such as SWE-bench have made this progress measurable by evaluating whether language models can resolve real GitHub issues through repository-level code changes [Jimenez et al., 2023]. However, as LLM-based repair systems become more complex, a single final resolved rate is no longer sufficient to explain how reliable a system actually is.

A resolved instance may result from autonomous reasoning, stronger prompting, better scaffolding, repeated sampling, tool feedback, human debugging, or manual patch construction. These differences matter because they affect reproducibility, cost, deployability, and the interpretation of the reported score. In particular, a repair pipeline that succeeds with human intervention should not be interpreted in the same way as a fully autonomous agent. This motivates a reliability-focused evaluation framework that separates autonomous repair, single-shot prompting, and guided human-in-the-loop repair.

This paper presents a provenance-aware, artifact-aware, and cost-conscious evaluation of LLM-based software repair on a 50-instance SWE-bench Lite target set. We compare three conditions. A0 is a clean autonomous diagnostic baseline evaluated on a standardized 10-instance subset. A1 is a full 50-instance human-engineered single-shot prompting condition. A2 is a full 50-instance failure-guided human-in-the-loop repair condition that combines model outputs with iterative failure diagnosis, targeted repair, validation, and SWE-bench evaluation.

The results show a sharp contrast between prompting and guided repair. The A0 autonomous diagnostic subset resolved 0/10 instances, and the A1 single-shot prompting condition resolved 1/50 instances. The guided A2 repair condition resolved 50/50 target instances, but this result is reported only as validated human-in-the-loop repair rather than model autonomy.

A central contribution of the study is provenance-aware reporting. The A2 result is separated into two evidence blocks: 20 pilot manual/targeted repairs supported by resolved evaluation reports and 30 expanded E3 repairs with patch-level artifacts. This distinction prevents overclaiming and makes clear which parts of the result are supported by patch files, evaluation reports, or retrospective metadata.

Overall, this paper argues that LLM software-agent evaluation should move beyond resolved rate alone. Reliable reporting should include intervention cost where reconstructable, artifact completeness, patch provenance, failure modes, and the boundary between autonomous and guided repair. The study is therefore positioned not as a new autonomous state-of-the-art repair agent, but as an evaluation-methodology and reliability-analysis study for LLM-based software repair.
""", encoding="utf-8")

# Keep non-cited introduction aligned too
(OUT / "introduction.md").write_text(
    intro_cited.read_text(encoding="utf-8").replace("# Introduction", "# Introduction Draft"),
    encoding="utf-8"
)

# ------------------------------------------------------------
# 3) Related + Method cited files
# ------------------------------------------------------------
related_cited = OUT / "related_work_literature_positioning_cited.md"
related_text = (OUT / "related_work_literature_positioning.md").read_text(encoding="utf-8", errors="replace")
related_text = related_text.replace("# Related Work and Literature Positioning Draft", "# Related Work and Literature Positioning")
related_text = related_text.replace(
    "SWE-bench introduced a realistic evaluation setting for language models by requiring them to resolve real GitHub issues through repository-level code edits.",
    "SWE-bench introduced a realistic evaluation setting for language models by requiring them to resolve real GitHub issues through repository-level code edits [Jimenez et al., 2023]."
)
related_text = related_text.replace(
    "Recent systems such as SWE-agent show that the interface between an agent and the development environment can strongly affect repair performance.",
    "Recent systems such as SWE-agent show that the interface between an agent and the development environment can strongly affect repair performance [Yang et al., 2024]."
)
related_text = related_text.replace(
    "Agentless approaches question whether complex autonomous agent loops are always necessary.",
    "Agentless approaches question whether complex autonomous agent loops are always necessary [Xia et al., 2024]."
)
related_text = related_text.replace(
    "AutoCodeRover and related work combine LLMs with code search, program structure, debugging signals, and fault localization.",
    "AutoCodeRover and related work combine LLMs with code search, program structure, debugging signals, and fault localization [Zhang et al., 2024]."
)
related_text = related_text.replace(
    "Recent discussions around SWE-bench variants emphasize that benchmark quality, leakage, contamination, and freshness affect reliability claims.",
    "Recent discussions around SWE-bench variants emphasize that benchmark quality, leakage, contamination, and freshness affect reliability claims [Badertdinov et al., 2025; Aleithan et al., 2024]."
)
related_text = related_text.replace(
    "This supports the need for evaluation protocols that report not only the final score but also artifact provenance, patch evidence, evaluation reports, and limitations.",
    "This supports the need for evaluation protocols that report not only the final score but also artifact provenance, patch evidence, evaluation reports, and limitations.\n\n## Open-Source Repair Pipelines\n\nOpen-source repair pipelines such as SWE-Fixer decompose issue resolution into retrieval, localization, editing, and validation stages [Xie et al., 2025]. This direction is relevant because it shows that reliable software repair often depends on structured workflow design rather than a single model response."
)
related_cited.write_text(related_text, encoding="utf-8")

method_cited = OUT / "methodology_experimental_design_cited.md"
method_text = (OUT / "methodology_experimental_design.md").read_text(encoding="utf-8", errors="replace")
method_text = method_text.replace("# Methodology and Experimental Design Draft", "# Methodology and Experimental Design")
method_text = method_text.replace(
    "The experiments use a 50-instance SWE-bench Lite target set selected for repair evaluation.",
    "The experiments use a 50-instance SWE-bench Lite target set selected for repair evaluation, following the repository-level issue-resolution setting introduced by SWE-bench [Jimenez et al., 2023]."
)
method_text = method_text.replace(
    "The A2 condition introduces a guided repair loop.",
    "The A2 condition introduces a guided repair loop, motivated by prior evidence that agent interfaces, localization, and structured repair workflows influence software-repair outcomes [Yang et al., 2024; Xia et al., 2024; Zhang et al., 2024]."
)
method_cited.write_text(method_text, encoding="utf-8")

# ------------------------------------------------------------
# 4) Build combined cited v7
# ------------------------------------------------------------
combined_cited = OUT / "full_manuscript_draft_combined_cited.md"

parts = [
    OUT / "abstract_contributions_rqs.md",
    intro_cited,
    related_cited,
    method_cited,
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

# Copy manuscript files to package
for src in [
    abstract_path,
    OUT / "introduction.md",
    intro_cited,
    related_cited,
    method_cited,
    combined_cited,
    OUT / "references.bib",
    OUT / "references_formatted.md",
    OUT / "references_notes.md",
]:
    if src.exists():
        shutil.copy2(src, TEXT / src.name)

# ------------------------------------------------------------
# 5) Build Word v7
# ------------------------------------------------------------
docx_path = OUT / "LLM_Agent_Reliability_Q1_Manuscript_Draft_v7_No_Overclaim.docx"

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

for pth in [
    OUT / "abstract_contributions_rqs.md",
    intro_cited,
    related_cited,
    method_cited,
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
# 6) Final audit v3
# ------------------------------------------------------------
audit_md = OUT / "final_q1_paper_gap_audit_v3.md"
audit_csv = OUT / "final_q1_paper_gap_audit_v3.csv"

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

# ZIP later, after audit copied

with audit_csv.open("w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=["category", "item", "status", "note"])
    writer.writeheader()
    writer.writerows(checks)

pass_n = sum(1 for x in checks if x["status"] == "PASS")
warn_n = sum(1 for x in checks if x["status"] == "WARN")
fail_n = sum(1 for x in checks if x["status"] == "FAIL")

lines = []
lines.append("# Final Q1 Paper Gap Audit v3")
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
lines.append(f"{SAFE_TITLE}")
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
# 7) README, checksum, ZIP
# ------------------------------------------------------------
readme_path = PKG / "README.md"
readme = readme_path.read_text(encoding="utf-8", errors="replace") if readme_path.exists() else "# Q1 Submission Package\n"

if "v7 no-overclaim manuscript" not in readme:
    readme += "\n## v7 no-overclaim manuscript added\n\n"
    readme += "- `manuscript_text/full_manuscript_draft_combined_cited.md`\n"
    readme += "- `audit_reports/final_q1_paper_gap_audit_v3.md`\n"
    readme += f"- Final recommended title: `{SAFE_TITLE}`\n"

readme += f"\nUpdated with v7 no-overclaim audit: {datetime.now().isoformat(timespec='seconds')}\n"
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
print("Word v7:", docx_path)
print("Combined cited:", combined_cited)
print("Audit v3:", audit_md)
print("ZIP:", zip_path)
print("PASS:", pass_n, "WARN:", warn_n, "FAIL:", fail_n)
