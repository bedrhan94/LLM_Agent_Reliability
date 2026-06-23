from pathlib import Path
import argparse
import json
import re
from datetime import datetime
from collections import Counter

ROOT = Path.cwd()
RUN = ROOT / "outputs" / "23_budgeted_a2_rerun_pilot"

def read_text(p, max_chars=None):
    txt = p.read_text(encoding="utf-8", errors="replace") if p.exists() else ""
    return txt if max_chars is None else txt[:max_chars]

def safe_load_json(p):
    try:
        return json.loads(read_text(p))
    except Exception as e:
        return {"__error__": str(e)}

def find_instance_dir(instance_id):
    matches = sorted((RUN / "instances").glob(f"*_{instance_id}"))
    if not matches:
        raise SystemExit(f"Instance dir not found: {instance_id}")
    return matches[0]

def extract_traceback_context(log_text):
    lines = log_text.splitlines()
    hit_indexes = []
    for i, line in enumerate(lines):
        if "LinAlgError" in line or "SVD did not converge" in line or "Traceback" in line:
            hit_indexes.append(i)

    chunks = []
    for idx in hit_indexes[:5]:
        start = max(0, idx - 25)
        end = min(len(lines), idx + 25)
        chunks.append((start + 1, end, lines[start:end]))
    return chunks

def extract_candidate_files(text):
    candidates = []
    patterns = [
        r"seaborn/[A-Za-z0-9_./-]+\.py",
        r"seaborn\\[A-Za-z0-9_./\\-]+\.py",
        r"/testbed/[A-Za-z0-9_./-]+\.py",
        r"[A-Za-z0-9_./-]*regression[A-Za-z0-9_./-]*\.py",
        r"[A-Za-z0-9_./-]*_statistics[A-Za-z0-9_./-]*\.py",
        r"[A-Za-z0-9_./-]*algorithms[A-Za-z0-9_./-]*\.py",
    ]
    for pat in patterns:
        candidates.extend(re.findall(pat, text))
    return candidates

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--instance_id", required=True)
    args = ap.parse_args()

    inst_dir = find_instance_dir(args.instance_id)
    art_dir = inst_dir / "00_existing_artifacts"

    log_file = next(art_dir.glob("*.log"), None)
    traj_file = next(art_dir.glob("*.traj.json"), None)
    analysis_file = next(art_dir.glob("*.analysis.json"), None)

    log_text = read_text(log_file) if log_file else ""
    traj_obj = safe_load_json(traj_file) if traj_file else {}
    analysis_obj = safe_load_json(analysis_file) if analysis_file else {}

    traj_text = json.dumps(traj_obj, ensure_ascii=False)[:500000]
    combined = log_text + "\n" + traj_text

    traceback_chunks = extract_traceback_context(log_text)
    candidate_files = Counter(extract_candidate_files(combined))

    # Also extract shell commands / repeated git diff loop count
    git_diff_count = len(re.findall(r"cd /testbed && git diff", log_text))
    no_patch_signals = {
        "has_patch": analysis_obj.get("has_patch"),
        "patch_line_count": analysis_obj.get("patch_line_count"),
        "has_complete_marker": analysis_obj.get("has_complete_marker"),
        "run_exit": analysis_obj.get("run_exit"),
        "has_no_tool_warning": analysis_obj.get("has_no_tool_warning"),
    }

    out = inst_dir / "03_localization_evidence.md"
    lines = []
    lines.append("# Localization Evidence")
    lines.append("")
    lines.append(f"Generated: {datetime.now().isoformat(timespec='seconds')}")
    lines.append(f"Instance: `{args.instance_id}`")
    lines.append("")
    lines.append("## Boundary")
    lines.append("")
    lines.append("This file supports a localization-guidance attempt. It is not a patch and not an evaluation result.")
    lines.append("")
    lines.append("## A1 failure summary from artifacts")
    lines.append("")
    for k, v in no_patch_signals.items():
        lines.append(f"- {k}: `{v}`")
    lines.append(f"- repeated_git_diff_count: `{git_diff_count}`")
    lines.append("")
    lines.append("## Candidate source-file mentions")
    lines.append("")
    if candidate_files:
        for file, n in candidate_files.most_common(30):
            lines.append(f"- `{file}` count={n}")
    else:
        lines.append("- No direct source-file candidate found by regex.")
    lines.append("")
    lines.append("## Traceback context chunks")
    lines.append("")
    if traceback_chunks:
        for start, end, chunk in traceback_chunks:
            lines.append(f"### Lines {start}-{end}")
            lines.append("")
            lines.append("```text")
            lines.extend(chunk)
            lines.append("```")
            lines.append("")
    else:
        lines.append("- No traceback context found.")
    lines.append("")
    lines.append("## Suggested localization note")
    lines.append("")
    lines.append("The A1 run timed out without producing a patch. The traceback signal points to NumPy polyfit/least-squares failure: `LinAlgError: SVD did not converge in Linear Least Squares`. The next repair attempt should localize the Seaborn regression path that calls polynomial fitting or regression estimation, then add a minimal guard/fallback for degenerate data rather than looping on empty `git diff`.")
    lines.append("")
    lines.append("## Suggested next log")
    lines.append("")
    lines.append("Use intervention_type=`localization_guidance`, patch_author_source=`no_patch`, human_role=`failure_analyst` unless you actually edit code.")
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print("DONE")
    print("Report:", out)
    print("repeated_git_diff_count:", git_diff_count)
    print("candidate_file_count:", len(candidate_files))

if __name__ == "__main__":
    main()
