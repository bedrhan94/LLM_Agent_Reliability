from pathlib import Path
import shutil
import zipfile
import hashlib
from datetime import datetime
import csv

from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT

ROOT = Path.cwd()
OUT = ROOT / "outputs" / "20_q1_manuscript"
PKG = ROOT / "outputs" / "21_q1_submission_package"
TEXT = PKG / "manuscript_text"
TABLES_SRC = ROOT / "outputs" / "19_q1_final_tables"

TEXT.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------------
# 1) Create cited Introduction
# ---------------------------------------------------------------------
intro_cited = OUT / "introduction_cited.md"
intro_cited.write_text("""# Introduction

Large language models are increasingly being integrated into software-engineering workflows as agents that can inspect repositories, localize bugs, edit code, and validate candidate patches. Benchmarks such as SWE-bench have made this progress measurable by evaluating whether language models can resolve real GitHub issues through repository-level code changes [Jimenez et al., 2023]. However, as LLM-based repair systems become more complex, a single final resolved rate is no longer sufficient to explain how reliable a system actually is.

A resolved instance may result from autonomous reasoning, stronger prompting, better scaffolding, repeated sampling, tool feedback, human debugging, or manual patch construction. These differences matter because they affect reproducibility, cost, deployability, and the interpretation of the reported score. In particular, a repair pipeline that succeeds with human intervention should not be interpreted in the same way as a fully autonomous agent. This motivates a reliability-focused evaluation framework that separates autonomous repair, single-shot prompting, and guided human-in-the-loop repair.

This paper presents a provenance-aware, artifact-aware, and cost-conscious evaluation of LLM-based software repair on a 50-instance SWE-bench Lite target set. We compare three conditions. A0 is a clean autonomous diagnostic baseline evaluated on a standardized 10-instance subset. A1 is a full 50-instance human-engineered single-shot prompting condition. A2 is a full 50-instance failure-guided human-in-the-loop repair condition that combines model outputs with iterative failure diagnosis, targeted repair, validation, and SWE-bench evaluation.

The results show a sharp contrast between prompting and guided repair. The A0 autonomous diagnostic subset resolved 0/10 instances, and the A1 single-shot prompting condition resolved 1/50 instances. In contrast, A2 resolved 50/50 target instances. We explicitly do not interpret this as autonomous model performance. Instead, A2 is reported as a guided repair condition and an upper-bound reliability estimate under human-in-the-loop intervention and validation.

A central contribution of the study is provenance-aware reporting. The A2 result is separated into two evidence blocks: 20 pilot manual/targeted repairs supported by resolved evaluation reports and 30 expanded E3 repairs with patch-level artifacts. This distinction prevents overclaiming and makes clear which parts of the result are supported by patch files, evaluation reports, or retrospective metadata.

Overall, this paper argues that LLM software-agent evaluation should move beyond resolved rate alone. Reliable reporting should include intervention cost where reconstructable, artifact completeness, patch provenance, failure modes, and the boundary between autonomous and guided repair. The study is therefore positioned not as a new autonomous state-of-the-art repair agent, but as an evaluation-methodology and reliability-analysis study for LLM-based software repair.
""", encoding="utf-8")

# ---------------------------------------------------------------------
# 2) Create cited Related Work
# ---------------------------------------------------------------------
related_cited = OUT / "related_work_literature_positioning_cited.md"
related_cited.write_text("""# Related Work and Literature Positioning

## SWE-bench and Real-World Software Repair Benchmarks

SWE-bench introduced a realistic evaluation setting for language models by requiring them to resolve real GitHub issues through repository-level code edits [Jimenez et al., 2023]. Unlike traditional code-generation benchmarks, SWE-bench tasks require long-context repository understanding, issue interpretation, localization, patch generation, and validation against tests. This makes SWE-bench and its variants an appropriate setting for evaluating LLM-based software-repair agents.

However, benchmark-level resolved rate does not fully explain how a repair was achieved. A high resolved rate may come from better autonomous reasoning, better scaffolding, repeated attempts, hidden human effort, stronger retrieval, or manual intervention. This motivates artifact-aware and cost-aware reporting.

## LLM Software-Engineering Agents

Recent systems such as SWE-agent show that the interface between an agent and the development environment can strongly affect repair performance [Yang et al., 2024]. These systems frame software repair as an interactive process in which the model can inspect files, edit code, and run tests. This line of work suggests that software-agent performance is not only a property of the language model, but also of the surrounding tools, action space, and feedback loop.

Our work follows this observation but focuses on reliability interpretation. Instead of reporting only whether a task is resolved, we separate autonomous prompting, human-engineered single-shot prompting, and failure-guided human-in-the-loop repair.

## Agentless and Localization-Repair Pipelines

Agentless approaches question whether complex autonomous agent loops are always necessary [Xia et al., 2024]. By separating localization from repair, they show that structured fault localization and targeted patch generation can be competitive with more interactive agent designs. This is important for our study because our A2 condition also shows that guided localization, failure diagnosis, and targeted repair can substantially improve outcomes compared with single-shot prompting.

The difference is that our study explicitly treats this guided process as human-in-the-loop repair rather than autonomous agent performance. This distinction is central to the paper’s contribution.

## Program-Analysis-Aware Repair

AutoCodeRover and related work combine LLMs with code search, program structure, debugging signals, and fault localization [Zhang et al., 2024]. These systems show that repository repair benefits from structured context selection rather than naive prompting alone. They also highlight the importance of cost, because repair quality must be balanced against the number of model calls, tool calls, and validation attempts.

Our work complements this literature by making provenance and retrospective cost reporting explicit. We do not claim that guided repair is autonomous; instead, we report it as an upper-bound reliability condition under validation and intervention.

## Benchmark Quality, Contamination, and Freshness

Recent discussions around SWE-bench variants emphasize that benchmark quality, leakage, contamination, and freshness affect reliability claims [Badertdinov et al., 2025; Aleithan et al., 2024]. If issue solutions are present in training data, issue discussions, or weak tests, a resolved result may overestimate true repair capability. Newer benchmark efforts and re-benchmarking pipelines attempt to address these issues by constructing fresher, more diverse, and more controlled software-engineering tasks.

This supports the need for evaluation protocols that report not only the final score but also artifact provenance, patch evidence, evaluation reports, and limitations.

## Open-Source Repair Pipelines

Open-source repair pipelines such as SWE-Fixer decompose issue resolution into retrieval, localization, editing, and validation stages [Xie et al., 2025]. This direction is relevant because it shows that reliable software repair often depends on structured workflow design rather than a single model response.

## Position of This Study

This study is positioned as an evaluation-methodology and reliability-analysis paper rather than a pure autonomous repair benchmark paper. The main contribution is not a new state-of-the-art autonomous software agent. Instead, the study shows that:

- single-shot prompting is unreliable on the selected 50-instance target set,
- failure-guided human-in-the-loop repair can achieve complete resolution under explicit provenance,
- resolved rate alone is insufficient for interpreting LLM software-agent reliability,
- and artifact completeness must be reported alongside performance.

## Key Gap Addressed

Prior work often emphasizes resolved rate, agent architecture, localization strategy, or model choice. Less attention is given to the distinction between autonomous repair, guided repair, manual intervention, and artifact completeness. This paper addresses that gap by reporting A0, A1, and A2 as separate conditions and by explicitly separating the A2 result into pilot20 evaluation-report evidence and expanded30 patch-level evidence.
""", encoding="utf-8")

# ---------------------------------------------------------------------
# 3) Create cited Methodology
# ---------------------------------------------------------------------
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

# Copy cited files to package
for src in [intro_cited, related_cited, method_cited]:
    shutil.copy2(src, TEXT / src.name)

# ---------------------------------------------------------------------
# 4) Build combined cited manuscript
# ---------------------------------------------------------------------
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
combined.append("# Cost-Aware Reliability Evaluation of LLM Software-Repair Agents")
combined.append("")
combined.append("## Full Draft with Inline Citation Markers")
combined.append("")

for p in parts:
    combined.append(f"\n<!-- SOURCE: {p.name} -->\n")
    combined.append(p.read_text(encoding="utf-8", errors="replace"))
    combined.append("\n")

combined_cited.write_text("\n".join(combined), encoding="utf-8")
shutil.copy2(combined_cited, TEXT / combined_cited.name)

# ---------------------------------------------------------------------
# 5) Update README and ZIP
# ---------------------------------------------------------------------
readme_path = PKG / "README.md"
readme = readme_path.read_text(encoding="utf-8", errors="replace") if readme_path.exists() else "# Q1 Submission Package\n"

if "full_manuscript_draft_combined_cited.md" not in readme:
    readme += "\n## Inline-cited manuscript draft added\n\n"
    readme += "- `manuscript_text/introduction_cited.md`\n"
    readme += "- `manuscript_text/related_work_literature_positioning_cited.md`\n"
    readme += "- `manuscript_text/methodology_experimental_design_cited.md`\n"
    readme += "- `manuscript_text/full_manuscript_draft_combined_cited.md`\n"

readme += f"\nUpdated with inline citations: {datetime.now().isoformat(timespec='seconds')}\n"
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

# ---------------------------------------------------------------------
# 6) Build Word v6
# ---------------------------------------------------------------------
docx_path = OUT / "LLM_Agent_Reliability_Q1_Manuscript_Draft_v6_Inline_Citations.docx"

def read_csv(path):
    with path.open("r", encoding="utf-8", errors="replace", newline="") as f:
        return list(csv.DictReader(f))

def add_md_text(doc, path, skip_title=False):
    text = path.read_text(encoding="utf-8", errors="replace")
    in_math = False
    math_buf = []

    for line in text.splitlines():
        s = line.strip()
        if not s:
            continue

        if s.startswith("<!--"):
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

add_md_text(doc, OUT / "abstract_contributions_rqs.md")
doc.add_page_break()

add_md_text(doc, intro_cited)
doc.add_page_break()

add_md_text(doc, related_cited)
doc.add_page_break()

add_md_text(doc, method_cited)
doc.add_page_break()

add_md_text(doc, OUT / "results_threats_artifact_text.md")
doc.add_page_break()

add_md_text(doc, OUT / "references_formatted.md")
doc.add_page_break()

doc.add_heading("Manuscript Tables", level=1)

add_csv_table(doc, "Table 1. Main A0/A1/A2 Results", TABLES_SRC / "table_12_manuscript_main_a0_a1_a2_results.csv")
add_csv_table(doc, "Table 2. A2 Provenance Summary", TABLES_SRC / "table_13_a2_provenance_summary.csv")
add_csv_table(doc, "Table 3. A2 Repository Distribution", TABLES_SRC / "table_14_a2_repo_distribution.csv")
add_csv_table(doc, "Table 4. A2 Patch Provenance Status", TABLES_SRC / "table_15_a2_patch_provenance_status.csv")

doc.save(docx_path)

print("DONE")
print("Inline cited combined:", combined_cited)
print("Word v6:", docx_path)
print("ZIP:", zip_path)
