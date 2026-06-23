from pathlib import Path
import argparse
import json
import re
from datetime import datetime

ROOT = Path.cwd()
RUN = ROOT / "outputs" / "23_budgeted_a2_rerun_pilot"

def read_text(path, max_chars=20000):
    if not path.exists():
        return ""
    txt = path.read_text(encoding="utf-8", errors="replace")
    if len(txt) > max_chars:
        return txt[:max_chars] + "\n...[TRUNCATED]..."
    return txt

def json_load(path):
    try:
        return json.loads(path.read_text(encoding="utf-8", errors="replace"))
    except Exception as e:
        return {"__json_error__": str(e)}

def patch_stats(patch_text):
    files = []
    add = 0
    delete = 0
    for line in patch_text.splitlines():
        if line.startswith("diff --git "):
            files.append(line)
        elif line.startswith("+") and not line.startswith("+++"):
            add += 1
        elif line.startswith("-") and not line.startswith("---"):
            delete += 1
    return files, add, delete

def extract_signals(txt):
    patterns = [
        "Traceback", "ERROR", "FAILED", "FAIL", "AssertionError",
        "ImportError", "TypeError", "ValueError", "KeyError",
        "resolved", "unresolved", "patch", "diff", "test"
    ]
    hits = []
    lines = txt.splitlines()
    for i, line in enumerate(lines, start=1):
        low = line.lower()
        if any(p.lower() in low for p in patterns):
            hits.append(f"L{i}: {line[:500]}")
    return hits[:80]

def summarize_json(obj, prefix=""):
    lines = []
    if isinstance(obj, dict):
        lines.append(f"{prefix}dict_keys: {list(obj.keys())[:30]}")
        for k, v in list(obj.items())[:20]:
            if isinstance(v, (str, int, float, bool)) or v is None:
                lines.append(f"{prefix}{k}: {str(v)[:500]}")
            elif isinstance(v, list):
                lines.append(f"{prefix}{k}: list_len={len(v)}")
            elif isinstance(v, dict):
                lines.append(f"{prefix}{k}: dict_keys={list(v.keys())[:20]}")
    elif isinstance(obj, list):
        lines.append(f"{prefix}list_len: {len(obj)}")
        if obj:
            lines.append(f"{prefix}first_item_type: {type(obj[0]).__name__}")
            if isinstance(obj[0], dict):
                lines.append(f"{prefix}first_item_keys: {list(obj[0].keys())[:30]}")
    else:
        lines.append(f"{prefix}{type(obj).__name__}: {str(obj)[:500]}")
    return lines

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--instance_id", required=True)
    args = ap.parse_args()

    # find instance dir
    matches = sorted((RUN / "instances").glob(f"*_{args.instance_id}"))
    if not matches:
        raise SystemExit(f"Instance dir not found for {args.instance_id}")
    inst_dir = matches[0]
    art_dir = inst_dir / "00_existing_artifacts"

    files = list(art_dir.glob("*"))
    log_file = next((p for p in files if p.suffix == ".log"), None)
    traj_file = next((p for p in files if p.name.endswith(".traj.json")), None)
    patch_file = next((p for p in files if p.suffix == ".patch"), None)
    pred_file = next((p for p in files if p.name.endswith(".predictions.jsonl")), None)
    status_file = next((p for p in files if p.name.endswith(".status.txt")), None)
    analysis_file = next((p for p in files if p.name.endswith(".analysis.json")), None)

    report = []
    report.append("# Auto Artifact Review")
    report.append("")
    report.append(f"Generated: {datetime.now().isoformat(timespec='seconds')}")
    report.append(f"Instance: `{args.instance_id}`")
    report.append("")
    report.append("## Important boundary")
    report.append("")
    report.append("This is an automatic artifact review. It is not human-time, not token cost, and not a new repair attempt.")
    report.append("Use it to support the next real logged inspection attempt.")
    report.append("")

    report.append("## Files found")
    report.append("")
    for p in files:
        report.append(f"- `{p.relative_to(ROOT)}` size={p.stat().st_size}")
    report.append("")

    if status_file:
        report.append("## Status file")
        report.append("")
        report.append("```text")
        report.append(read_text(status_file, 5000))
        report.append("```")
        report.append("")

    if analysis_file:
        obj = json_load(analysis_file)
        report.append("## Analysis JSON summary")
        report.append("")
        report.append("```text")
        report.extend(summarize_json(obj))
        report.append("```")
        report.append("")

    if patch_file:
        patch = read_text(patch_file, 50000)
        files_changed, add, delete = patch_stats(patch)
        report.append("## Patch summary")
        report.append("")
        report.append(f"- files_changed_count: {len(files_changed)}")
        report.append(f"- added_lines_proxy: {add}")
        report.append(f"- deleted_lines_proxy: {delete}")
        report.append("")
        report.append("### Diff headers")
        report.append("")
        report.append("```text")
        report.extend(files_changed[:30])
        report.append("```")
        report.append("")
        report.append("### Patch preview")
        report.append("")
        report.append("```diff")
        report.append(patch[:8000])
        report.append("```")
        report.append("")

    if pred_file:
        pred_txt = read_text(pred_file, 12000)
        report.append("## Prediction JSONL preview")
        report.append("")
        report.append("```text")
        report.append(pred_txt)
        report.append("```")
        report.append("")

    if traj_file:
        traj = json_load(traj_file)
        report.append("## Trajectory JSON summary")
        report.append("")
        report.append("```text")
        report.extend(summarize_json(traj))
        report.append("```")
        report.append("")

    if log_file:
        log_txt = read_text(log_file, 40000)
        signals = extract_signals(log_txt)
        report.append("## Log signal lines")
        report.append("")
        report.append("```text")
        report.extend(signals if signals else ["No obvious signal lines found in truncated scan."])
        report.append("```")
        report.append("")

    report.append("## Suggested next logged attempt")
    report.append("")
    report.append("After you read this report, log a real failure-inspection attempt. Do not mark resolved yet unless you run evaluation.")
    report.append("")
    report.append("```bash")
    report.append("python scripts/q1_expansion/28_log_budgeted_a2_attempt.py \\")
    report.append(f'  --instance_id "{args.instance_id}" \\')
    report.append("  --intervention_type failure_inspection \\")
    report.append("  --patch_author_source no_patch \\")
    report.append("  --human_role failure_analyst \\")
    report.append("  --elapsed_minutes GERCEK_OKUMA_DAKIKASI \\")
    report.append('  --prompt_or_action_summary "Reviewed existing log, trajectory, patch, prediction, status and analysis artifacts for failure localization." \\')
    report.append(f'  --files_inspected "{art_dir.relative_to(ROOT)}" \\')
    report.append("  --local_test_result not_run \\")
    report.append("  --swebench_resolved not_run \\")
    report.append('  --notes "Initial artifact inspection only; no new patch/evaluation in this attempt."')
    report.append("```")

    out = inst_dir / "02_auto_artifact_review.md"
    out.write_text("\n".join(report) + "\n", encoding="utf-8")

    print("DONE")
    print("Report:", out)
    print("Open/inspect with:")
    print(f"less {out}")
    print("")
    print("Quick preview:")
    print("\n".join(report[:80]))

if __name__ == "__main__":
    main()
