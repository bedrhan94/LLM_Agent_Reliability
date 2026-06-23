from pathlib import Path
import csv
from collections import Counter

ROOT = Path.cwd()
OUT = ROOT / "outputs" / "15_q1_expansion_audit"
OUT.mkdir(parents=True, exist_ok=True)

FOCUS_PREFIXES = [
    "outputs/09_final_pilot_lock",
    "outputs/12_swebench_expanded",
    "outputs/13_human_prompt_ablation",
    "outputs/14_final_analysis",
    "outputs/15_q1_expansion_audit",
    "configs/q1_expansion",
    "docs/q1_expansion",
    "scripts/q1_expansion",
]

SKIP = {".venv", ".git", "__pycache__", "site-packages", ".cache"}

def ok(p):
    rel = p.relative_to(ROOT)
    if any(part in SKIP for part in rel.parts):
        return False
    s = str(rel)
    return any(s.startswith(x) for x in FOCUS_PREFIXES)

files = sorted(
    [p for p in ROOT.rglob("*") if p.is_file() and ok(p)],
    key=lambda x: str(x)
)

def kind(p):
    e = p.suffix.lower()
    if e == ".csv":
        return "csv"
    if e in [".md", ".txt"]:
        return "text"
    if e == ".json":
        return "json"
    if e == ".jsonl":
        return "jsonl"
    if e in [".patch", ".diff"]:
        return "patch"
    return "other"

counts = Counter(kind(p) for p in files)

csv_rows = []
for p in files:
    if p.suffix.lower() != ".csv":
        continue
    rel = str(p.relative_to(ROOT))
    try:
        with p.open("r", encoding="utf-8", errors="replace", newline="") as f:
            r = csv.reader(f)
            header = next(r, [])
            n = sum(1 for _ in r)
        csv_rows.append((rel, n, len(header), " | ".join(header[:40])))
    except Exception as e:
        csv_rows.append((rel, "ERR", "ERR", str(e)))

key_words = [
    "a0", "a1", "a2", "final_comparison", "human_prompt",
    "failure", "taxonomy", "patch", "resolved", "swebench",
    "pilot", "batch", "manifest"
]

key_files = []
for p in files:
    rel = str(p.relative_to(ROOT))
    low = rel.lower()
    if any(k in low for k in key_words):
        key_files.append(rel)

with (OUT / "focused_q1_all_files.txt").open("w", encoding="utf-8") as f:
    for p in files:
        f.write(str(p.relative_to(ROOT)) + "\n")

with (OUT / "focused_q1_key_files.txt").open("w", encoding="utf-8") as f:
    for x in key_files:
        f.write(x + "\n")

with (OUT / "focused_q1_csv_schema_summary.csv").open("w", encoding="utf-8") as f:
    f.write("path,rows_without_header,n_columns,columns\n")
    for rel, n, c, cols in csv_rows:
        safe_cols = cols.replace('"', '""')
        f.write(f'"{rel}","{n}","{c}","{safe_cols}"\n')

lines = []
lines.append("# Focused Q1 Existing Artifact Audit")
lines.append("")
lines.append(f"Project root: `{ROOT}`")
lines.append("")
lines.append("## File counts")
for k, v in sorted(counts.items()):
    lines.append(f"- {k}: {v}")

lines.append("")
lines.append("## Key files detected")
for x in key_files[:250]:
    lines.append(f"- `{x}`")

lines.append("")
lines.append("## CSV schemas detected")
for rel, n, c, cols in csv_rows[:120]:
    lines.append(f"- `{rel}`: rows={n}, cols={c}, columns={cols}")

(OUT / "focused_q1_existing_artifacts.md").write_text("\n".join(lines), encoding="utf-8")

print("DONE")
print(OUT / "focused_q1_existing_artifacts.md")
