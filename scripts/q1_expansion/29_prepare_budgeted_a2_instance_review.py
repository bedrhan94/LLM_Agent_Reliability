from pathlib import Path
import argparse
import csv
import shutil
from datetime import datetime

ROOT = Path.cwd()
RUN = ROOT / "outputs" / "23_budgeted_a2_rerun_pilot"
TARGETS = RUN / "budgeted_a2_pilot10_targets.csv"
PROXY = ROOT / "outputs" / "22_q1_strengthening" / "a2_retrospective_budget_artifact_proxy_PRECISE.csv"

def read_csv(path):
    with path.open("r", encoding="utf-8", errors="replace", newline="") as f:
        return list(csv.DictReader(f))

def safe_name(s):
    return "".join(c if c.isalnum() or c in "._-" else "_" for c in s)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--instance_id", required=True)
    args = ap.parse_args()

    targets = read_csv(TARGETS)
    proxy = read_csv(PROXY)

    target = next((r for r in targets if r["instance_id"] == args.instance_id), None)
    if not target:
        raise SystemExit(f"Instance not in pilot targets: {args.instance_id}")

    pr = next((r for r in proxy if r["instance_id"] == args.instance_id), None)
    if not pr:
        raise SystemExit(f"Instance not in precise proxy table: {args.instance_id}")

    order = int(target["pilot_order"])
    inst_dir = RUN / "instances" / f"{order:02d}_{args.instance_id}"
    art_dir = inst_dir / "00_existing_artifacts"
    art_dir.mkdir(parents=True, exist_ok=True)

    files_text = pr.get("example_matched_files", "")
    files = [x.strip() for x in files_text.split("|") if x.strip()]

    copied = []
    missing = []

    for rel in files:
        src = ROOT / rel
        if src.exists() and src.is_file():
            dst = art_dir / safe_name(src.name)
            shutil.copy2(src, dst)
            copied.append((rel, str(dst.relative_to(ROOT))))
        else:
            missing.append(rel)

    checklist = inst_dir / "01_review_checklist.md"

    lines = []
    lines.append("# Budgeted A2 Review Checklist")
    lines.append("")
    lines.append(f"Generated: {datetime.now().isoformat(timespec='seconds')}")
    lines.append("")
    lines.append("## Instance")
    lines.append("")
    lines.append(f"- instance_id: `{args.instance_id}`")
    lines.append(f"- pilot_order: `{order}`")
    lines.append(f"- repository: `{target.get('repository', '')}`")
    lines.append(f"- provenance_block: `{target.get('provenance_block', '')}`")
    lines.append("")
    lines.append("## What to do now")
    lines.append("")
    lines.append(f"1. Inspect copied artifacts in: `{art_dir}`")
    lines.append("2. Identify failed behavior / failure mode / suspected file or function.")
    lines.append("3. Do not claim resolved until an actual test or SWE-bench evaluation confirms it.")
    lines.append("4. After real inspection, log one attempt with `28_log_budgeted_a2_attempt.py`.")
    lines.append("")
    lines.append("## Example log command template")
    lines.append("")
    lines.append("python scripts/q1_expansion/28_log_budgeted_a2_attempt.py \\")
    lines.append(f'  --instance_id "{args.instance_id}" \\')
    lines.append("  --intervention_type failure_inspection \\")
    lines.append("  --patch_author_source no_patch \\")
    lines.append("  --human_role failure_analyst \\")
    lines.append("  --elapsed_minutes GERCEK_DAKIKA \\")
    lines.append('  --prompt_or_action_summary "Inspected prior artifacts and identified suspected failure/localization." \\')
    lines.append('  --files_inspected "BURAYA_GERCEK_DOSYALAR" \\')
    lines.append("  --local_test_result not_run \\")
    lines.append("  --swebench_resolved not_run \\")
    lines.append('  --notes "BURAYA_KISA_NOT"')
    lines.append("")
    lines.append("## Copied artifacts")
    lines.append("")
    if copied:
        for src, dst in copied:
            lines.append(f"- `{src}` -> `{dst}`")
    else:
        lines.append("- none")
    lines.append("")
    lines.append("## Missing artifacts")
    lines.append("")
    if missing:
        for x in missing:
            lines.append(f"- `{x}`")
    else:
        lines.append("- none")

    checklist.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print("DONE")
    print("Instance dir:", inst_dir)
    print("Copied artifacts:", len(copied))
    print("Missing artifacts:", len(missing))
    print("Checklist:", checklist)

if __name__ == "__main__":
    main()
