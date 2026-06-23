# -*- coding: utf-8 -*-
from pathlib import Path
from datetime import datetime
import pandas as pd
import matplotlib.pyplot as plt

BASE = Path("outputs/14_final_analysis")
TABLE_DIR = BASE / "tables"
REPORT_DIR = BASE / "reports"
FIG_DIR = BASE / "figures"

TABLE_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)
FIG_DIR.mkdir(parents=True, exist_ok=True)

def md_escape(x):
    return str(x).replace("|", "\\|").replace("\n", " ")

def simple_md_table(df):
    if df.empty:
        return "_No rows._"
    cols = list(df.columns)
    lines = []
    lines.append("| " + " | ".join(cols) + " |")
    lines.append("| " + " | ".join(["---"] * len(cols)) + " |")
    for _, r in df.iterrows():
        lines.append("| " + " | ".join(md_escape(r[c]) for c in cols) + " |")
    return "\n".join(lines)

def bool_series(s):
    return s.astype(str).str.lower().isin(["true", "1", "yes"])

# Input files
comp_path = TABLE_DIR / "a0_a1_a2_final_comparison.csv"
human_path = Path("outputs/13_human_prompt_ablation/_final_summary/human_prompt_v3_final_results_summary.csv")
a0_path = Path("outputs/12_swebench_expanded/e3_50_tables/batch_01_general_status_summary.csv")
e3_path = Path("outputs/12_swebench_expanded/e3_50_tables/e3_next30_status_tracker.csv")
pilot_path = Path("outputs/09_final_pilot_lock/_final_summary/pilot20_unique_resolved_summary.csv")

comp = pd.read_csv(comp_path, dtype=str).fillna("")
human = pd.read_csv(human_path, dtype=str).fillna("")
a0 = pd.read_csv(a0_path, dtype=str).fillna("")
e3 = pd.read_csv(e3_path, dtype=str).fillna("")
pilot = pd.read_csv(pilot_path, dtype=str).fillna("")

# Numeric conversions
comp["completed"] = comp["completed"].astype(int)
comp["total"] = comp["total"].astype(int)
comp["resolved"] = comp["resolved"].astype(int)
comp["success_rate"] = comp["success_rate"].astype(float)
comp["patch_produced_count"] = comp["patch_produced_count"].astype(int)

human["patch_line_count"] = pd.to_numeric(human["patch_line_count"], errors="coerce").fillna(0).astype(int)

# ---------------------------------------------------------------------
# Table 1: Experimental condition design
# ---------------------------------------------------------------------
condition_design = pd.DataFrame([
    {
        "condition": "A0",
        "name": "General autonomous baseline",
        "scope": "10-instance clean diagnostic subset",
        "model_or_protocol": "qwen3_8b_general_autonomous_mini_swe_agent",
        "human_intervention": "No manual repair",
        "purpose": "Measure baseline autonomous agent behavior",
        "important_note": "Not full 50; later general-run artifacts were partial/audit-style."
    },
    {
        "condition": "A1",
        "name": "Human-prompt single-shot",
        "scope": "50 target instances",
        "model_or_protocol": "qwen3_8b_human_prompt_v3",
        "human_intervention": "No manual repair after prompt",
        "purpose": "Measure whether structured human prompt alone is sufficient",
        "important_note": "Full 50-instance ablation."
    },
    {
        "condition": "A2",
        "name": "Failure-guided repair pipeline",
        "scope": "50 target instances",
        "model_or_protocol": "Failure-guided human-in-the-loop repair + SWE-bench validation",
        "human_intervention": "Yes, explicitly reported",
        "purpose": "Measure effect of failure analysis, validation, and targeted repair loop",
        "important_note": "Full 50-instance guided repair condition."
    },
])

condition_design.to_csv(TABLE_DIR / "experimental_condition_design.csv", index=False, encoding="utf-8")
(REPORT_DIR / "experimental_condition_design.md").write_text(
    "# Experimental Condition Design\n\n"
    f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
    + simple_md_table(condition_design),
    encoding="utf-8"
)

# ---------------------------------------------------------------------
# Table 2: Patch production funnel by condition
# ---------------------------------------------------------------------
funnel = comp[[
    "condition", "sample_scope", "completed", "total", "patch_produced_count", "resolved", "success_rate"
]].copy()

funnel["patch_production_rate"] = funnel["patch_produced_count"] / funnel["total"]
funnel["resolved_given_patch_rate"] = funnel.apply(
    lambda r: r["resolved"] / r["patch_produced_count"] if r["patch_produced_count"] else 0,
    axis=1
)

funnel.to_csv(TABLE_DIR / "patch_production_funnel_by_condition.csv", index=False, encoding="utf-8")
(REPORT_DIR / "patch_production_funnel_by_condition.md").write_text(
    "# Patch Production Funnel by Condition\n\n"
    f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
    + simple_md_table(funnel),
    encoding="utf-8"
)

# ---------------------------------------------------------------------
# Table 3: A1 repo-level outcome summary
# ---------------------------------------------------------------------
repo_outcome = pd.crosstab(human["repo"], human["outcome"]).reset_index()
for col in ["no_patch", "unresolved", "resolved", "patch_eval_error"]:
    if col not in repo_outcome.columns:
        repo_outcome[col] = 0

repo_outcome["total"] = repo_outcome[["no_patch", "unresolved", "resolved", "patch_eval_error"]].sum(axis=1)
repo_outcome["resolved_rate"] = repo_outcome["resolved"] / repo_outcome["total"]

repo_outcome = repo_outcome[[
    "repo", "total", "no_patch", "unresolved", "patch_eval_error", "resolved", "resolved_rate"
]].sort_values(["resolved_rate", "total"], ascending=[True, False])

repo_outcome.to_csv(TABLE_DIR / "a1_repo_level_outcome_summary.csv", index=False, encoding="utf-8")
(REPORT_DIR / "a1_repo_level_outcome_summary.md").write_text(
    "# A1 Repo-Level Outcome Summary\n\n"
    f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
    + simple_md_table(repo_outcome),
    encoding="utf-8"
)

# ---------------------------------------------------------------------
# Table 4: A1 patch line stats
# ---------------------------------------------------------------------
patch_rows = human[human["patch_line_count"] > 0].copy()

if patch_rows.empty:
    patch_stats = pd.DataFrame(columns=[
        "outcome", "patch_count", "min_patch_lines", "median_patch_lines",
        "mean_patch_lines", "max_patch_lines"
    ])
else:
    patch_stats = (
        patch_rows.groupby("outcome")["patch_line_count"]
        .agg(
            patch_count="count",
            min_patch_lines="min",
            median_patch_lines="median",
            mean_patch_lines="mean",
            max_patch_lines="max",
        )
        .reset_index()
    )

patch_stats.to_csv(TABLE_DIR / "a1_patch_line_statistics.csv", index=False, encoding="utf-8")
(REPORT_DIR / "a1_patch_line_statistics.md").write_text(
    "# A1 Patch Line Statistics\n\n"
    f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
    + simple_md_table(patch_stats),
    encoding="utf-8"
)

# ---------------------------------------------------------------------
# Table 5: A2 batch-level resolution summary
# ---------------------------------------------------------------------
rows = []
rows.append({
    "group": "pilot20",
    "total": len(pilot),
    "resolved": len(pilot),
    "success_rate": 1.0 if len(pilot) else 0,
})

for batch, g in e3.groupby("batch"):
    total = len(g)
    resolved = (g["resolved"].astype(str).str.lower() == "true").sum()
    rows.append({
        "group": batch,
        "total": total,
        "resolved": int(resolved),
        "success_rate": resolved / total if total else 0,
    })

a2_batch = pd.DataFrame(rows)
a2_batch.to_csv(TABLE_DIR / "a2_batch_level_resolution_summary.csv", index=False, encoding="utf-8")
(REPORT_DIR / "a2_batch_level_resolution_summary.md").write_text(
    "# A2 Batch-Level Resolution Summary\n\n"
    f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
    + simple_md_table(a2_batch),
    encoding="utf-8"
)

# ---------------------------------------------------------------------
# Table 6: A0 general failure summary
# ---------------------------------------------------------------------
a0_failure = a0["general_outcome"].value_counts().rename_axis("general_outcome").reset_index(name="count")
a0_failure["percentage"] = a0_failure["count"] / len(a0) if len(a0) else 0

a0_failure.to_csv(TABLE_DIR / "a0_general_failure_summary.csv", index=False, encoding="utf-8")
(REPORT_DIR / "a0_general_failure_summary.md").write_text(
    "# A0 General Baseline Failure Summary\n\n"
    f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
    + simple_md_table(a0_failure),
    encoding="utf-8"
)

# ---------------------------------------------------------------------
# Figures
# ---------------------------------------------------------------------

# Figure 3: patch funnel by condition
plt.figure(figsize=(9, 5))
x = range(len(funnel))
width = 0.25

plt.bar([i - width for i in x], funnel["completed"], width=width, label="Completed")
plt.bar(list(x), funnel["patch_produced_count"], width=width, label="Patch produced")
plt.bar([i + width for i in x], funnel["resolved"], width=width, label="Resolved")

plt.xticks(list(x), ["A0", "A1", "A2"])
plt.ylabel("Instance count")
plt.title("Patch Production and Resolution Funnel")
plt.legend()

for i, r in funnel.iterrows():
    plt.text(i - width, r["completed"] + 0.7, str(int(r["completed"])), ha="center")
    plt.text(i, r["patch_produced_count"] + 0.7, str(int(r["patch_produced_count"])), ha="center")
    plt.text(i + width, r["resolved"] + 0.7, str(int(r["resolved"])), ha="center")

plt.tight_layout()
plt.savefig(FIG_DIR / "patch_production_funnel_by_condition.png", dpi=300)
plt.close()

# Figure 4: A1 repo-level outcomes stacked
plot_cols = ["no_patch", "unresolved", "patch_eval_error", "resolved"]
repo_plot = repo_outcome.set_index("repo")[plot_cols]

plt.figure(figsize=(10, 6))
ax = repo_plot.plot(kind="barh", stacked=True, figsize=(10, 6))
ax.set_xlabel("Instance count")
ax.set_ylabel("Repository")
ax.set_title("A1 Human-Prompt Outcomes by Repository")
plt.tight_layout()
plt.savefig(FIG_DIR / "a1_repo_level_outcome_distribution.png", dpi=300)
plt.close()

# Figure 5: A1 patch line counts among patch-producing runs
patch_plot = patch_rows[["instance_id", "patch_line_count", "outcome"]].sort_values("patch_line_count")

plt.figure(figsize=(10, 6))
if not patch_plot.empty:
    plt.barh(patch_plot["instance_id"], patch_plot["patch_line_count"])
    plt.xlabel("Patch line count")
    plt.ylabel("Instance")
    plt.title("A1 Patch Line Counts for Patch-Producing Runs")
else:
    plt.text(0.5, 0.5, "No patch-producing runs", ha="center", va="center")
    plt.axis("off")
plt.tight_layout()
plt.savefig(FIG_DIR / "a1_patch_line_counts.png", dpi=300)
plt.close()

# Figure 6: A2 batch-level resolution
plt.figure(figsize=(8, 5))
bars = plt.bar(a2_batch["group"], a2_batch["success_rate"])
plt.ylim(0, 1.1)
plt.ylabel("Success rate")
plt.title("A2 Resolution Rate by Batch")

for bar, (_, r) in zip(bars, a2_batch.iterrows()):
    plt.text(
        bar.get_x() + bar.get_width() / 2,
        bar.get_height() + 0.03,
        f"{int(r['resolved'])}/{int(r['total'])}",
        ha="center",
        va="bottom"
    )

plt.tight_layout()
plt.savefig(FIG_DIR / "a2_batch_level_resolution_rate.png", dpi=300)
plt.close()

# Figure 7: A0 general failure outcomes
plt.figure(figsize=(8, 5))
bars = plt.bar(a0_failure["general_outcome"], a0_failure["count"])
plt.ylabel("Instance count")
plt.title("A0 General Baseline Failure Outcomes")
plt.xticks(rotation=25, ha="right")

for bar, count in zip(bars, a0_failure["count"]):
    plt.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.2, str(int(count)), ha="center")

plt.tight_layout()
plt.savefig(FIG_DIR / "a0_general_failure_outcomes.png", dpi=300)
plt.close()

# Master report
master_lines = []
master_lines.append("# Extra Final Analysis Artifacts")
master_lines.append("")
master_lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
master_lines.append("")
master_lines.append("## New Tables")
master_lines.append("")
for p in sorted(TABLE_DIR.glob("*.csv")):
    if p.name in [
        "experimental_condition_design.csv",
        "patch_production_funnel_by_condition.csv",
        "a1_repo_level_outcome_summary.csv",
        "a1_patch_line_statistics.csv",
        "a2_batch_level_resolution_summary.csv",
        "a0_general_failure_summary.csv",
    ]:
        master_lines.append(f"- `{p}`")
master_lines.append("")
master_lines.append("## New Figures")
master_lines.append("")
for p in sorted(FIG_DIR.glob("*.png")):
    master_lines.append(f"- `{p}`")

(REPORT_DIR / "extra_final_analysis_artifacts_inventory.md").write_text(
    "\n".join(master_lines),
    encoding="utf-8"
)

print("EXTRA_ARTIFACTS_CREATED")
print()
print("New tables:")
for p in [
    TABLE_DIR / "experimental_condition_design.csv",
    TABLE_DIR / "patch_production_funnel_by_condition.csv",
    TABLE_DIR / "a1_repo_level_outcome_summary.csv",
    TABLE_DIR / "a1_patch_line_statistics.csv",
    TABLE_DIR / "a2_batch_level_resolution_summary.csv",
    TABLE_DIR / "a0_general_failure_summary.csv",
]:
    print(" -", p)

print()
print("New figures:")
for p in [
    FIG_DIR / "patch_production_funnel_by_condition.png",
    FIG_DIR / "a1_repo_level_outcome_distribution.png",
    FIG_DIR / "a1_patch_line_counts.png",
    FIG_DIR / "a2_batch_level_resolution_rate.png",
    FIG_DIR / "a0_general_failure_outcomes.png",
]:
    print(" -", p)
