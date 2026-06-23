"""Extract git patch and write prediction JSONL for strengthening conditions."""
import argparse, json, re, sys
from pathlib import Path

CONDITION_META = {
    "a1_run2":     {"model_tag": "qwen3_8b_human_prompt_v3_run2",      "model_name": "qwen3_8b"},
    "a1b_run2":    {"model_tag": "qwen25coder_7b_human_prompt_v3_run2", "model_name": "qwen25coder_7b"},
    "a1c_control": {"model_tag": "qwen3_8b_textbased_human_prompt_v3",  "model_name": "qwen3_8b_textbased"},
}

PATCH_RE = re.compile(r"(diff --git .+?)(?=diff --git |\Z)", re.DOTALL)
COMPLETE_RE = re.compile(r"COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT")

# Lines that signal we've left the diff and entered log/agent output
_NON_DIFF_RE = re.compile(
    r"^(mini-swe-agent|User:|Tool:|────|Agent wants to|Exit:|Aborted\.|"
    r"\[extract\]|\[a1)"
)


def clean_patch(patch: str) -> str:
    """Truncate at agent-log boundary, then join terminal-wrapped continuation lines."""
    lines = patch.splitlines()
    # Step 1: strip trailing log content
    clean = []
    for line in lines:
        if _NON_DIFF_RE.match(line):
            break
        clean.append(line)
    while clean and not clean[-1].strip():
        clean.pop()
    # Step 2: join continuation lines (terminal line-wrap artifacts)
    # A valid diff line starts with: space, +, -, @, d(iff), i(ndex), \, or is empty
    joined = []
    i = 0
    while i < len(clean):
        line = clean[i]
        while (i + 1 < len(clean)
               and clean[i + 1]
               and clean[i + 1][0] not in (' ', '+', '-', '@', 'd', 'i', '\\')
               and line and line[0] in (' ', '+', '-', '@', 'd', 'i', '\\')):
            i += 1
            line = line + clean[i]
        joined.append(line)
        i += 1
    return "\n".join(joined)


def extract_from_log(log_text: str) -> str | None:
    diff_blocks = list(PATCH_RE.finditer(log_text))
    if diff_blocks:
        return clean_patch(diff_blocks[-1].group(0).strip())
    return None


def extract_from_traj(traj: dict) -> str | None:
    for obs in reversed(traj.get("observations", [])):
        text = obs.get("output", "") if isinstance(obs, dict) else str(obs)
        if "diff --git" in text:
            m = PATCH_RE.search(text)
            if m:
                return clean_patch(m.group(0).strip())
    return None


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--instance", required=True)
    p.add_argument("--condition", default="a1c_control")
    args = p.parse_args()

    meta = CONDITION_META[args.condition]
    model_tag = meta["model_tag"]
    model_name = meta["model_name"]

    safe_id = args.instance.replace("/", "_").replace(":", "_")
    base = Path(f"outputs/22_q1_strengthening/{args.condition}/runs")

    log_path  = base / "raw_logs"  / f"{safe_id}.{model_tag}.log"
    traj_path = base / "raw_trajs" / f"{safe_id}.{model_tag}.traj.json"
    patch_dir = base.parent / "runs" / "patches"
    pred_dir  = base.parent / "runs" / "predictions"
    meta_dir  = base / "meta"

    # create dirs
    for d in [patch_dir, pred_dir, meta_dir]:
        d.mkdir(parents=True, exist_ok=True)

    patch_path = patch_dir / f"{safe_id}.{model_tag}.patch"
    pred_path  = pred_dir  / f"{safe_id}.{model_tag}.predictions.jsonl"
    analysis_path = meta_dir / f"{safe_id}.{model_tag}.analysis.json"

    patch = None
    log_text = log_path.read_text(errors="replace") if log_path.exists() else ""
    # COMPLETE marker appears in the system prompt too, so only count it in tool output
    # Check if the model actually ran echo COMPLETE... (appears after a tool output or at end)
    has_complete = bool(COMPLETE_RE.search(log_text))

    # RUN_EXIT is written to the status file, not the log; check status file
    status_path = meta_dir / f"{safe_id}.{model_tag}.status.txt"
    interrupted = False
    if status_path.exists():
        status_text = status_path.read_text(errors="replace")
        exit_lines = [l for l in status_text.splitlines() if l.startswith("RUN_EXIT=")]
        if exit_lines:
            last_exit = exit_lines[-1].split("=", 1)[1].strip()
            interrupted = (last_exit == "124")

    patch = extract_from_log(log_text)

    if not patch and traj_path.exists():
        try:
            traj = json.loads(traj_path.read_text(errors="replace"))
            patch = extract_from_traj(traj)
        except Exception:
            pass

    # Filter test-only patches
    if patch:
        if all(line.startswith("+++ b/tests") or line.startswith("--- a/tests")
               for line in patch.splitlines() if line.startswith(("+++", "---"))):
            patch = None

    has_patch = bool(patch and patch.strip())

    if has_patch:
        patch_path.write_text(patch)
        pred_path.write_text(json.dumps({
            "instance_id": args.instance,
            "model_name_or_path": model_name,
            "model_patch": patch
        }) + "\n")
    else:
        pred_path.write_text(json.dumps({
            "instance_id": args.instance,
            "model_name_or_path": model_name,
            "model_patch": ""
        }) + "\n")

    analysis = {
        "instance_id": args.instance,
        "condition": args.condition,
        "model_tag": model_tag,
        "has_patch": has_patch,
        "has_complete_marker": has_complete,
        "interrupted": interrupted,
        "patch_lines": len(patch.splitlines()) if has_patch else 0,
    }
    analysis_path.write_text(json.dumps(analysis, indent=2))

    print(f"[extract] {args.instance} → has_patch={has_patch}, complete={has_complete}, interrupted={interrupted}")


if __name__ == "__main__":
    main()
