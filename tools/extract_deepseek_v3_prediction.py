# -*- coding: utf-8 -*-
"""Extract patch and write prediction JSONL for a DeepSeek V3 run.

Mirrors extract_human_prompt_prediction.py but uses the multimodel output dir.
"""
import argparse
import json
import re
from pathlib import Path

MODEL_TAG_DEFAULT = "deepseek_v3_human_prompt_v3"
RUN_BASE = Path("outputs/16_q1_multimodel_runs/deepseek_v3/runs")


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
    for marker in ["\n</output>", "\n────────────────", "\nUser:", "\nmini-swe-agent (step", "\nRUN_EXIT=", "\nEND_TIME="]:
        if marker in patch:
            patch = patch.split(marker, 1)[0].strip()

    return patch + "\n"


def traj_text(traj_path: Path) -> str:
    if not traj_path.exists():
        return ""
    try:
        data = json.loads(read_text(traj_path))
    except Exception:
        return read_text(traj_path)
    parts = []
    if isinstance(data, dict):
        for m in data.get("messages", []):
            if isinstance(m, dict):
                parts.append(str(m.get("content", "")))
    return "\n".join(parts)


def parse_status(path: Path) -> dict:
    out = {}
    for line in read_text(path).splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            out[k.strip()] = v.strip()
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--instance", required=True)
    ap.add_argument("--model-tag", default=MODEL_TAG_DEFAULT)
    args = ap.parse_args()

    safe_id = args.instance.replace("/", "_").replace(":", "_")
    model_tag = args.model_tag

    log_path = RUN_BASE / "raw_logs" / f"{safe_id}.{model_tag}.log"
    traj_path = RUN_BASE / "raw_trajs" / f"{safe_id}.{model_tag}.traj.json"
    status_path = RUN_BASE / "meta" / f"{safe_id}.{model_tag}.status.txt"

    patch_dir = RUN_BASE / "patches"
    pred_dir = RUN_BASE / "predictions"
    meta_dir = RUN_BASE / "meta"
    for d in [patch_dir, pred_dir, meta_dir]:
        d.mkdir(parents=True, exist_ok=True)

    log_text = read_text(log_path)
    tr_text = traj_text(traj_path)
    patch = extract_patch(log_text) or extract_patch(tr_text)

    patch_path = patch_dir / f"{safe_id}.{model_tag}.patch"
    pred_path = pred_dir / f"{safe_id}.{model_tag}.predictions.jsonl"
    analysis_path = meta_dir / f"{safe_id}.{model_tag}.analysis.json"

    combined = log_text + "\n" + tr_text
    has_complete = bool(re.search(
        r"<output>\s*COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT\s*</output>",
        combined, flags=re.DOTALL,
    ))
    has_diff = bool(patch.strip())
    has_no_tool = "No tool calls found in the response" in log_text
    status_text = read_text(status_path)
    interrupted = ("^C" in log_text or "RUN_EXIT=1" in status_text
                   or "RUN_EXIT=124" in status_text or "RUN_EXIT=137" in status_text)

    status = parse_status(status_path)
    run_exit = status.get("RUN_EXIT", "")

    if patch.strip():
        patch_path.write_text(patch, encoding="utf-8")
        row = {"instance_id": args.instance, "model_name_or_path": f"deepseek_v3_{model_tag}", "model_patch": patch}
        pred_path.write_text(json.dumps(row, ensure_ascii=False) + "\n", encoding="utf-8")
    else:
        patch_path.write_text("", encoding="utf-8")
        pred_path.write_text("", encoding="utf-8")

    analysis = {
        "instance_id": args.instance,
        "model_tag": model_tag,
        "run_exit": run_exit,
        "has_patch": has_diff,
        "has_complete_marker": has_complete,
        "has_no_tool_warning": has_no_tool,
        "interrupted": interrupted,
        "patch_line_count": len(patch.splitlines()) if patch else 0,
        "log_path": str(log_path),
        "traj_path": str(traj_path),
        "patch_path": str(patch_path),
        "prediction_path": str(pred_path),
    }
    analysis_path.write_text(json.dumps(analysis, indent=2, ensure_ascii=False), encoding="utf-8")

    print("ANALYSIS:")
    print(json.dumps(analysis, indent=2, ensure_ascii=False))
    print("\nPATCH_HEAD:")
    print("\n".join(patch.splitlines()[:30]) if patch else "NO PATCH")


if __name__ == "__main__":
    main()
