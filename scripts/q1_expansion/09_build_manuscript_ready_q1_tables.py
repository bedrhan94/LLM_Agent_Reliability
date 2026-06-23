from pathlib import Path
import csv
from collections import Counter, defaultdict

ROOT = Path.cwd()
OUT_TABLE = ROOT / "outputs" / "19_q1_final_tables"
OUT_DOC = ROOT / "outputs" / "20_q1_manuscript"
OUT_TABLE.mkdir(parents=True, exist_ok=True)
OUT_DOC.mkdir(parents=True, exist_ok=True)

CLEAN = ROOT / "outputs/18_q1_costed_hitl/a2_costed_iteration_log_MERGED_50_VERIFIED_CLEAN_PATCH_PROVENANCE.csv"
BASE = ROOT / "outputs/14_final_analysis/tables/a0_a1_a2_final_comparison.csv"

def read_csv(path):
    with path.open("r", encoding="utf-8", errors="replace", newline="") as f:
        return list(csv.DictReader(f))

def write_csv(path, rows, fieldnames):
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fieldnames})

clean_rows = read_csv(CLEAN)
base_rows = read_csv(BASE)

# Main A0/A1/A2 table with corrected explicit labels
main_rows = []
for r in base_rows:
    main_rows.append({
        "condition": r.get("condition", ""),
        "model_or_protocol": r.get("model_or_protocol", ""),
        "sample_scope": r.get("sample_scope", ""),
        "completed": r.get("completed", ""),
        "total": r.get("total", ""),
        "resolved": r.get("resolved", ""),
        "success_rate": r.get("success_rate", ""),
        "patch_produced_count": r.get("patch_produced_count", ""),
        "manual_repair": r.get("manual_repair", ""),
        "comparison_note": r.get("comparison_note", ""),
    })

write_csv(
    OUT_TABLE / "table_12_manuscript_main_a0_a1_a2_results.csv",
    main_rows,
    [
        "condition", "model_or_protocol", "sample_scope", "completed", "total",
        "resolved", "success_rate", "patch_produced_count", "manual_repair",
        "comparison_note"
    ]
)

# A2 provenance summary
prov_counts = Counter(r["source_provenance"] for r in clean_rows)
patch_status_counts = Counter(r["final_patch_path_status"] for r in clean_rows)
resolved_counts = Counter(r["resolved_verified_final"] for r in clean_rows)

prov_rows = []
for prov, n in sorted(prov_counts.items()):
    rows = [r for r in clean_rows if r["source_provenance"] == prov]
    resolved = sum(1 for r in rows if r["resolved_verified_final"] == "True")
    patch_ok = sum(1 for r in rows if r["final_patch_path_status"].startswith("OK"))
    eval_only = sum(1 for r in rows if r["final_patch_path_status"] == "MISSING_REPAIRED_PATCH_FILE_EVAL_REPORT_ONLY")
    prov_rows.append({
        "a2_provenance_block": prov,
        "instances": n,
        "resolved_verified": resolved,
        "patch_file_available": patch_ok,
        "eval_report_only": eval_only,
        "interpretation": (
            "Expanded E3 repair artifacts with patch files"
            if "expanded30" in prov
            else "Pilot targeted/manual repairs with resolved evaluation evidence; repaired patch files not fully recoverable"
        ),
    })

write_csv(
    OUT_TABLE / "table_13_a2_provenance_summary.csv",
    prov_rows,
    [
        "a2_provenance_block", "instances", "resolved_verified",
        "patch_file_available", "eval_report_only", "interpretation"
    ]
)

# Repo distribution
repo_counts = Counter(r["repo"] for r in clean_rows)
repo_rows = [{"repo": repo, "instances": n} for repo, n in repo_counts.most_common()]
write_csv(OUT_TABLE / "table_14_a2_repo_distribution.csv", repo_rows, ["repo", "instances"])

# Patch status summary
patch_rows = [{"final_patch_path_status": k, "count": v} for k, v in sorted(patch_status_counts.items())]
write_csv(OUT_TABLE / "table_15_a2_patch_provenance_status.csv", patch_rows, ["final_patch_path_status", "count"])

# Manuscript text
md = []
md.append("# Manuscript-ready Results Notes")
md.append("")
md.append("## Main A0/A1/A2 result")
md.append("")
md.append("The final 50-instance target set shows a sharp contrast between autonomous prompting and guided repair. "
          "The clean A0 autonomous baseline subset resolved 0/10 instances, while the A1 human-engineered single-shot prompt condition resolved 1/50 instances. "
          "The A2 failure-guided human-in-the-loop repair condition resolved 50/50 target instances.")
md.append("")
md.append("## A2 provenance statement")
md.append("")
md.append("The A2 result is reported with two explicit provenance blocks rather than as a single homogeneous artifact source. "
          "Twenty resolved instances originate from the pilot manual/targeted repair phase, and thirty resolved instances originate from the expanded E3 batch repair phase. "
          "All 50 instances are linked to resolved evaluation evidence. Patch-file provenance is complete for the expanded 30-instance block, while the pilot 20-instance block is retained as evaluation-report evidence because final repaired patch files are not fully recoverable in the current artifact tree.")
md.append("")
md.append("## Reviewer-safe limitation wording")
md.append("")
md.append("Because A2 is a retrospective human-in-the-loop repair condition, it should not be interpreted as an autonomous agent success rate. "
          "Instead, A2 estimates the upper-bound reliability achievable when model outputs are combined with iterative failure diagnosis, manual or targeted repair, and SWE-bench validation. "
          "Cost fields such as human minutes and model-call counts are reconstructed where possible and otherwise marked as unavailable retrospective metadata.")
md.append("")
md.append("## Tables generated")
md.append("")
md.append("- `outputs/19_q1_final_tables/table_12_manuscript_main_a0_a1_a2_results.csv`")
md.append("- `outputs/19_q1_final_tables/table_13_a2_provenance_summary.csv`")
md.append("- `outputs/19_q1_final_tables/table_14_a2_repo_distribution.csv`")
md.append("- `outputs/19_q1_final_tables/table_15_a2_patch_provenance_status.csv`")

(OUT_DOC / "manuscript_ready_results_notes.md").write_text("\n".join(md), encoding="utf-8")

print("DONE")
print(OUT_TABLE / "table_12_manuscript_main_a0_a1_a2_results.csv")
print(OUT_TABLE / "table_13_a2_provenance_summary.csv")
print(OUT_TABLE / "table_14_a2_repo_distribution.csv")
print(OUT_TABLE / "table_15_a2_patch_provenance_status.csv")
print(OUT_DOC / "manuscript_ready_results_notes.md")
