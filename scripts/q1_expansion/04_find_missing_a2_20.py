from pathlib import Path
import csv
import re
from collections import defaultdict

ROOT = Path.cwd()
OUT = ROOT / "outputs" / "18_q1_costed_hitl"
OUT.mkdir(parents=True, exist_ok=True)

MANIFEST = ROOT / "outputs/12_swebench_expanded/e3_50_plan/e3_target50_manifest_balanced.csv"
COVERAGE = ROOT / "outputs/19_q1_final_tables/table_07_manifest_vs_a2_artifact_coverage.csv"

SEARCH_ROOTS = [
    ROOT / "outputs/09_final_pilot_lock",
    ROOT / "outputs/12_swebench_expanded",
    ROOT / "outputs/13_human_prompt_ablation",
    ROOT / "outputs/14_final_analysis",
]

SKIP_PARTS = {".venv", ".git", "__pycache__", "site-packages", ".cache"}

def read_csv(path):
    with path.open("r", encoding="utf-8", errors="replace", newline="") as f:
        return list(csv.DictReader(f))

def write_csv(path, rows, fieldnames):
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fieldnames})

def get_manifest_ids():
    rows = read_csv(MANIFEST)
    ids = []
    for r in rows:
        found = ""
        for v in r.values():
            v = str(v)
            if "__" in v and re.search(r"-\d+", v):
                found = v.strip()
                break
        if found:
            ids.append(found)
    return ids

def normalize_variants(instance_id):
    # astropy__astropy-12907
    variants = {instance_id}
    variants.add(instance_id.replace("__", "_"))
    variants.add(instance_id.replace("__", "-"))
    variants.add(instance_id.replace("-", "_"))
    variants.add(instance_id.replace("__", "__").replace("-", "_"))

    if "__" in instance_id:
        org, repo_issue = instance_id.split("__", 1)
        variants.add(repo_issue)               # astropy-12907
        variants.add(repo_issue.replace("-", "_"))
        variants.add(repo_issue.replace("-", ""))
        if "-" in repo_issue:
            repo, issue = repo_issue.rsplit("-", 1)
            variants.add(issue)
            variants.add(repo + issue)
            variants.add(repo + "_" + issue)
    return sorted(variants, key=len, reverse=True)

def file_kind(p):
    s = p.suffix.lower()
    if s == ".csv": return "csv"
    if s == ".json": return "json"
    if s == ".jsonl": return "jsonl"
    if s in {".patch", ".diff"}: return "patch"
    if s in {".md", ".txt", ".log"}: return "textlog"
    return "other"

all_files = []
for root in SEARCH_ROOTS:
    if not root.exists():
        continue
    for p in root.rglob("*"):
        if not p.is_file():
            continue
        rel = p.relative_to(ROOT)
        if any(part in SKIP_PARTS for part in rel.parts):
            continue
        all_files.append(p)

manifest_ids = get_manifest_ids()
coverage_rows = read_csv(COVERAGE) if COVERAGE.exists() else []
missing_ids = [r["instance_id"] for r in coverage_rows if r.get("a2_artifacts_found") == "False"]

rows = []
debug_lines = []

for inst in missing_ids:
    variants = normalize_variants(inst)
    hits = []
    for p in all_files:
        rel = str(p.relative_to(ROOT))
        low = rel.lower()
        if any(v.lower() in low for v in variants):
            hits.append(p)

    counts = defaultdict(int)
    for p in hits:
        counts[file_kind(p)] += 1

    likely_roots = sorted(set(str(p.relative_to(ROOT)).split("/")[1] if str(p.relative_to(ROOT)).startswith("outputs/") else "" for p in hits))
    likely_dirs = sorted(set(str(p.parent.relative_to(ROOT)) for p in hits))[:20]

    rows.append({
        "instance_id": inst,
        "hit_count": len(hits),
        "patch_hits": counts["patch"],
        "json_hits": counts["json"],
        "jsonl_hits": counts["jsonl"],
        "csv_hits": counts["csv"],
        "textlog_hits": counts["textlog"],
        "other_hits": counts["other"],
        "likely_output_sections": ";".join([x for x in likely_roots if x]),
        "top_dirs": " | ".join(likely_dirs),
    })

    debug_lines.append(f"\n# {inst}")
    if hits:
        for p in hits[:80]:
            debug_lines.append(str(p.relative_to(ROOT)))
    else:
        debug_lines.append("NO_HITS")

write_csv(
    OUT / "missing_20_global_artifact_search_summary.csv",
    rows,
    [
        "instance_id",
        "hit_count",
        "patch_hits",
        "json_hits",
        "jsonl_hits",
        "csv_hits",
        "textlog_hits",
        "other_hits",
        "likely_output_sections",
        "top_dirs",
    ],
)

(OUT / "missing_20_global_artifact_search_DEBUG.txt").write_text("\n".join(debug_lines), encoding="utf-8")

print("DONE")
print("Missing IDs searched:", len(missing_ids))
print("Wrote:")
print("-", OUT / "missing_20_global_artifact_search_summary.csv")
print("-", OUT / "missing_20_global_artifact_search_DEBUG.txt")
