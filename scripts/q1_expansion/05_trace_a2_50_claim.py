from pathlib import Path
import csv
import json
import re

ROOT = Path.cwd()
OUT = ROOT / "outputs" / "18_q1_costed_hitl"
OUT.mkdir(parents=True, exist_ok=True)

TARGET_FILES = [
    ROOT / "outputs/14_final_analysis/tables/a0_a1_a2_final_comparison.csv",
    ROOT / "outputs/14_final_analysis/reports/a0_a1_a2_final_comparison.md",
    ROOT / "outputs/09_final_pilot_lock/_final_summary/pilot20_unique_resolved_summary.csv",
    ROOT / "outputs/09_final_pilot_lock/final_20_instance_status.md",
    ROOT / "outputs/09_final_pilot_lock/pilot_case_summary.csv",
    ROOT / "outputs/12_swebench_expanded/e3_50_plan/e3_target50_manifest_balanced.csv",
    ROOT / "outputs/12_swebench_expanded/e3_50_plan/e3_target50_manifest.csv",
]

def read_text(path):
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except Exception as e:
        return f"READ_ERROR: {e}"

def read_csv(path):
    try:
        with path.open("r", encoding="utf-8", errors="replace", newline="") as f:
            return list(csv.DictReader(f))
    except Exception:
        return []

def extract_instance_ids_from_text(text):
    return sorted(set(re.findall(r"[A-Za-z0-9_.-]+__[A-Za-z0-9_.-]+-\d+", text)))

def extract_instance_ids_from_csv(path):
    ids = []
    for r in read_csv(path):
        for v in r.values():
            s = str(v)
            ids += re.findall(r"[A-Za-z0-9_.-]+__[A-Za-z0-9_.-]+-\d+", s)
    return sorted(set(ids))

lines = []
lines.append("# Trace A2 50/50 Claim")
lines.append("")

for p in TARGET_FILES:
    lines.append(f"## `{p.relative_to(ROOT)}`")
    lines.append(f"- exists: {p.exists()}")
    if not p.exists():
        lines.append("")
        continue

    if p.suffix.lower() == ".csv":
        rows = read_csv(p)
        lines.append(f"- csv rows: {len(rows)}")
        if rows:
            lines.append(f"- columns: {' | '.join(rows[0].keys())}")
            lines.append("")
            lines.append("### First rows")
            for r in rows[:8]:
                lines.append("```")
                for k, v in r.items():
                    lines.append(f"{k}: {v}")
                lines.append("```")
        ids = extract_instance_ids_from_csv(p)
        lines.append(f"- instance ids detected: {len(ids)}")
        for x in ids[:80]:
            lines.append(f"  - {x}")

    else:
        txt = read_text(p)
        ids = extract_instance_ids_from_text(txt)
        lines.append(f"- text chars: {len(txt)}")
        lines.append(f"- instance ids detected: {len(ids)}")
        for x in ids[:80]:
            lines.append(f"  - {x}")
        lines.append("")
        lines.append("### First 120 lines")
        lines.append("```")
        lines.extend(txt.splitlines()[:120])
        lines.append("```")

    lines.append("")

# Search all outputs/14 and outputs/09 for A2/50/resolved references
lines.append("# Grep-like trace in outputs/14_final_analysis and outputs/09_final_pilot_lock")
patterns = ["A2", "50/50", "resolved", "success_rate", "failure-guided", "human-in-the-loop"]
roots = [
    ROOT / "outputs/14_final_analysis",
    ROOT / "outputs/09_final_pilot_lock",
]
for root in roots:
    lines.append(f"\n## root `{root.relative_to(ROOT)}`")
    if not root.exists():
        lines.append("MISSING")
        continue
    for p in sorted(root.rglob("*")):
        if not p.is_file() or p.suffix.lower() not in {".md", ".txt", ".csv", ".json"}:
            continue
        txt = read_text(p)
        hit = any(q.lower() in txt.lower() for q in patterns)
        if hit:
            lines.append(f"- `{p.relative_to(ROOT)}`")

(OUT / "trace_a2_50_claim.md").write_text("\n".join(lines), encoding="utf-8")

print("DONE")
print(OUT / "trace_a2_50_claim.md")
