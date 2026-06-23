# -*- coding: utf-8 -*-
import argparse
import json
import re
from pathlib import Path


def read_text(path: Path) -> str:
    if path.exists():
        return path.read_text(encoding="utf-8", errors="replace")
    return ""


def extract_patch(text: str) -> str:
    if not text:
        return ""

    matches = re.findall(
        r"(diff --git a/.*?)(?=\n</output>|\n─{10,}|\nUser:|\nmini-swe-agent \(step|\nRUN_EXIT=|\nEND_TIME=|\Z)",
        text,
        flags=re.DOTALL,
    )

    if not matches:
        matches = re.findall(r"(diff --git a/.*)", text, flags=re.DOTALL)

    if not matches:
        return ""

    patch = matches[-1].strip()

    cut_markers = [
        "\n</output>",
        "\n────────────────",
        "\nUser:",
        "\nmini-swe-agent (step",
        "\nRUN_EXIT=",
        "\nEND_TIME=",
    ]
    for marker in cut_markers:
        if marker in patch:
            patch = patch.split(marker, 1)[0].strip()

    return patch + "\n"



def normalize_wrapped_diff(patch: str) -> str:
    """Repair console-wrapped diff hunks.

    mini-swe-agent/rich output can wrap long context lines. In a valid unified
    diff, hunk body lines must start with space, +, -, or \\. Wrapped fragments
    often start with plain text, which makes `patch` fail with "malformed patch".
    """
    if not patch:
        return ""

    out = []
    in_hunk = False

    for line in patch.splitlines():
        if line.startswith("diff --git "):
            in_hunk = False
            out.append(line)
            continue

        if line.startswith(("index ", "--- ", "+++ ")):
            out.append(line)
            continue

        if line.startswith("@@ "):
            in_hunk = True
            out.append(line)
            continue

        if in_hunk and line and not line.startswith((" ", "+", "-", "\\")):
            # Console-wrapped continuation of previous hunk line.
            if out:
                out[-1] = out[-1] + line.strip()
            else:
                out.append(line)
            continue

        out.append(line)

    return "\n".join(out).rstrip() + "\n"

def traj_text(traj_path: Path) -> str:
    if not traj_path.exists():
        return ""

    raw = read_text(traj_path)
    try:
        data = json.loads(raw)
    except Exception:
        return raw

    parts = []
    if isinstance(data, dict):
        for m in data.get("messages", []):
            if isinstance(m, dict):
                parts.append(str(m.get("content", "")))
    return "\n".join(parts)


def parse_status(status_path: Path) -> dict:
    out = {}
    for line in read_text(status_path).splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            out[k.strip()] = v.strip()
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--instance", required=True)
    ap.add_argument("--model-tag", default="qwen3_8b_human_prompt_v1")
    ap.add_argument("--run-dir", default="outputs/13_human_prompt_ablation/runs/single_shot_v1")
    args = ap.parse_args()

    run_dir = Path(args.run_dir)
    safe_id = args.instance.replace("/", "_").replace(":", "_")

    log_path = run_dir / "raw_logs" / f"{safe_id}.{args.model_tag}.log"
    traj_path = run_dir / "raw_trajs" / f"{safe_id}.{args.model_tag}.traj.json"
    status_path = run_dir / "meta" / f"{safe_id}.{args.model_tag}.status.txt"

    patch_dir = run_dir / "patches"
    pred_dir = run_dir / "predictions"
    meta_dir = run_dir / "meta"
    patch_dir.mkdir(parents=True, exist_ok=True)
    pred_dir.mkdir(parents=True, exist_ok=True)
    meta_dir.mkdir(parents=True, exist_ok=True)

    log_text = read_text(log_path)
    tr_text = traj_text(traj_path)
    combined = log_text + "\n" + tr_text

    patch = normalize_wrapped_diff(extract_patch(log_text) or extract_patch(tr_text))

    patch_path = patch_dir / f"{safe_id}.{args.model_tag}.patch"
    pred_path = pred_dir / f"{safe_id}.{args.model_tag}.predictions.jsonl"
    analysis_path = meta_dir / f"{safe_id}.{args.model_tag}.analysis.json"

    if patch.strip():
        patch_path.write_text(patch, encoding="utf-8")
        row = {
            "instance_id": args.instance,
            "model_name_or_path": args.model_tag,
            "model_patch": patch,
        }
        pred_path.write_text(json.dumps(row, ensure_ascii=False) + "\n", encoding="utf-8")
    else:
        patch_path.write_text("", encoding="utf-8")
        pred_path.write_text("", encoding="utf-8")

    status = parse_status(status_path)
    has_complete = bool(re.search(
        r"<output>\s*COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT\s*</output>",
        combined,
        flags=re.DOTALL,
    ))
    has_no_tool_warning = "No tool calls found in the response" in log_text

    analysis = {
        "instance_id": args.instance,
        "model_tag": args.model_tag,
        "run_exit": status.get("RUN_EXIT", ""),
        "log_path": str(log_path),
        "traj_path": str(traj_path),
        "patch_path": str(patch_path),
        "prediction_path": str(pred_path),
        "has_patch": bool(patch.strip()),
        "patch_line_count": len(patch.splitlines()) if patch else 0,
        "has_complete_marker": has_complete,
        "has_no_tool_warning": has_no_tool_warning,
    }
    analysis_path.write_text(json.dumps(analysis, indent=2, ensure_ascii=False), encoding="utf-8")

    print("HUMAN_PROMPT_ANALYSIS:")
    print(json.dumps(analysis, indent=2, ensure_ascii=False))
    print("\nPATCH_HEAD:")
    print("\n".join(patch.splitlines()[:50]) if patch else "NO PATCH")
    print("\nWRITTEN:")
    print(patch_path)
    print(pred_path)
    print(analysis_path)


if __name__ == "__main__":
    main()
