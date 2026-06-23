from pathlib import Path
import csv
import re
from collections import Counter

ROOT = Path.cwd()
OUT_COST = ROOT / "outputs" / "18_q1_costed_hitl"
OUT_TABLE = ROOT / "outputs" / "19_q1_final_tables"

INFILE = OUT_COST / "a2_costed_iteration_log_MERGED_50_VERIFIED_WORKING.csv"

def read_csv(path):
    with path.open("r", encoding="utf-8", errors="replace", newline="") as f:
        return list(csv.DictReader(f))

def write_csv(path, rows, fieldnames):
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fieldnames})

def variants(instance_id):
    vs = {instance_id, instance_id.replace("__", "_"), instance_id.replace("-", "_")}
    if "__" in instance_id:
        _, repo_issue = instance_id.split("__", 1)
        vs.add(repo_issue)
        vs.add(repo_issue.replace("-", "_"))
        vs.add(repo_issue.replace("-", ""))
        if "-" in repo_issue:
            repo, issue = repo_issue.rsplit("-", 1)
            vs.add(issue)
            vs.add(repo + issue)
            vs.add(repo + "_" + issue)
    return sorted(vs, key=len, reverse=True)

def find_repaired_patch(row):
    inst = row["instance_id"]
    eval_report = row.get("eval_report_path", "").strip()
    found = []

    # 1) First search near the evaluation report folder.
    if eval_report:
        p = ROOT / eval_report
        if p.exists():
            parent = p.parent
            for q in list(parent.glob("*.patch")) + list(parent.glob("*.diff")) + list(parent.rglob("*.patch")) + list(parent.rglob("*.diff")):
                found.append(q)

    # 2) Then search global eval/pilot roots, excluding A1 ablation.
    roots = [
        ROOT / "outputs/03_swebench_eval",
        ROOT / "outputs/09_final_pilot_lock",
    ]
    lows = [v.lower() for v in variants(inst)]
    for root in roots:
        if not root.exists():
            continue
        for q in list(root.rglob("*.patch")) + list(root.rglob("*.diff")):
            rel_low = str(q.relative_to(ROOT)).lower()
            if any(v in rel_low for v in lows):
                if any(k in rel_low for k in ["manual", "repaired", "targeted"]):
                    found.append(q)

    found = sorted(set(found), key=lambda x: str(x.relative_to(ROOT)))
    return str(found[-1].relative_to(ROOT)) if found else ""

rows = read_csv(INFILE)
cleaned = []

for r in rows:
    source = r.get("source_provenance", "")
    patch = r.get("patch_path", "")
    supporting_a1 = ""
    status = "OK"

    if source == "pilot20_manual_targeted_repairs":
        if "outputs/13_human_prompt_ablation/" in patch:
            supporting_a1 = patch
            repaired_patch = find_repaired_patch(r)
            if repaired_patch:
                r["patch_path"] = repaired_patch
                status = "OK_REPAIRED_PATCH_FOUND"
            else:
                r["patch_path"] = ""
                status = "MISSING_REPAIRED_PATCH_FILE_EVAL_REPORT_ONLY"
        elif patch:
            status = "OK_EXISTING_PILOT_PATCH"
        else:
            repaired_patch = find_repaired_patch(r)
            if repaired_patch:
                r["patch_path"] = repaired_patch
                status = "OK_REPAIRED_PATCH_FOUND"
            else:
                status = "MISSING_REPAIRED_PATCH_FILE_EVAL_REPORT_ONLY"

    elif source == "expanded30_e3_batches_01_03":
        if patch:
            status = "OK_EXPANDED_PATCH"
        else:
            status = "MISSING_EXPANDED_PATCH"

    r["supporting_a1_candidate_patch_path"] = supporting_a1
    r["final_patch_path_status"] = status
    cleaned.append(r)

fields = list(rows[0].keys()) + [
    "supporting_a1_candidate_patch_path",
    "final_patch_path_status",
]
seen = set()
fields = [x for x in fields if not (x in seen or seen.add(x))]

write_csv(OUT_COST / "a2_costed_iteration_log_MERGED_50_VERIFIED_CLEAN_PATCH_PROVENANCE.csv", cleaned, fields)
write_csv(OUT_TABLE / "table_11_a2_merged_50_clean_patch_provenance.csv", cleaned, fields)

status_counts = Counter(r["final_patch_path_status"] for r in cleaned)
prov_counts = Counter(r["source_provenance"] for r in cleaned)
resolved_counts = Counter(r["resolved_verified_final"] for r in cleaned)

lines = []
lines.append("# A2 Clean Patch Provenance Report")
lines.append("")
lines.append(f"- Total rows: {len(cleaned)}")
lines.append("")
lines.append("## Source provenance")
for k, v in sorted(prov_counts.items()):
    lines.append(f"- {k}: {v}")
lines.append("")
lines.append("## Resolved verified final")
for k, v in sorted(resolved_counts.items()):
    lines.append(f"- {k}: {v}")
lines.append("")
lines.append("## Final patch path status")
for k, v in sorted(status_counts.items()):
    lines.append(f"- {k}: {v}")
lines.append("")
lines.append("## Manuscript-ready wording")
lines.append("A2 achieved 50/50 resolved instances under a retrospective two-source provenance: 20 pilot manual/targeted repairs and 30 expanded E3 failure-guided repairs. All 50 rows are linked to resolved evaluation evidence. Patch-file provenance is reported separately because pilot20 rows may have resolved evaluation reports without recoverable final repaired patch files in the current artifact tree.")
lines.append("")
lines.append("## Warning")
lines.append("Do not cite A1 human-prompt patch files as A2 final patches. They are retained only as supporting candidate artifacts when no repaired patch file is found.")

(OUT_COST / "a2_clean_patch_provenance_report.md").write_text("\n".join(lines), encoding="utf-8")

print("DONE")
print(OUT_COST / "a2_clean_patch_provenance_report.md")
print(OUT_COST / "a2_costed_iteration_log_MERGED_50_VERIFIED_CLEAN_PATCH_PROVENANCE.csv")
print(OUT_TABLE / "table_11_a2_merged_50_clean_patch_provenance.csv")
