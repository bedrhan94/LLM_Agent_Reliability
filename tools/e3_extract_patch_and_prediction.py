# -*- coding: utf-8 -*-
import argparse
import json
import re
from pathlib import Path

import pandas as pd


def read_text(path):
    if path.exists():
        return path.read_text(encoding="utf-8", errors="replace")
    return ""


def extract_patch(text):
    if not text:
        return ""

    # Log veya trajectory içinde görünen diff bloklarını yakala.
    matches = re.findall(
        r"(diff --git a/.*?)(?=\n</output>|\n─{10,}|\nUser:|\nmini-swe-agent \(step|\Z)",
        text,
        flags=re.DOTALL,
    )

    if not matches:
        matches = re.findall(
            r"(diff --git a/.*)",
            text,
            flags=re.DOTALL,
        )

    if not matches:
        return ""

    patch = matches[-1].strip()

    # Trailing log parçalarını temizle.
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


def traj_text(traj_path):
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


def parse_status(status_path):
    out = {}
    for line in read_text(status_path).splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            out[k.strip()] = v.strip()
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--instance", required=True)
    ap.add_argument("--batch", default="batch_01")
    ap.add_argument("--model-tag", default="qwen3_8b_general")
    args = ap.parse_args()

    base = Path("outputs/12_swebench_expanded/e3_50_runs") / args.batch
    tables = Path("outputs/12_swebench_expanded/e3_50_tables")

    safe_id = args.instance.replace("/", "_").replace(":", "_")

    log_path = base / "raw_logs" / f"{safe_id}.{args.model_tag}.log"
    traj_path = base / "raw_trajs" / f"{safe_id}.{args.model_tag}.traj.json"
    status_path = base / "meta" / f"{safe_id}.{args.model_tag}.status.txt"

    patch_dir = base / "patches"
    pred_dir = base / "predictions"
    meta_dir = base / "meta"
    patch_dir.mkdir(parents=True, exist_ok=True)
    pred_dir.mkdir(parents=True, exist_ok=True)
    meta_dir.mkdir(parents=True, exist_ok=True)

    log_text = read_text(log_path)
    tr_text = traj_text(traj_path)

    patch = extract_patch(log_text) or extract_patch(tr_text)

    patch_path = patch_dir / f"{safe_id}.{args.model_tag}.patch"
    pred_path = pred_dir / f"{safe_id}.{args.model_tag}.predictions.jsonl"
    analysis_path = meta_dir / f"{safe_id}.{args.model_tag}.analysis.json"

    combined_text = log_text + "\n" + tr_text
    # Prompt içinde geçen marker sayılmaz; gerçek tool output içinde görünmeli.
    has_complete = bool(re.search(
        r"<output>\s*COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT\s*</output>",
        combined_text,
        flags=re.DOTALL,
    ))
    has_diff = bool(patch.strip())
    has_no_tool_warning = "No tool calls found in the response" in log_text
    status_text = read_text(status_path)
    interrupted = (
        "^C" in log_text
        or "RUN_EXIT=1" in status_text
        or "RUN_EXIT=124" in status_text
        or "RUN_EXIT=137" in status_text
    )

    status = parse_status(status_path)
    run_exit = status.get("RUN_EXIT", "")

    if patch.strip():
        patch_path.write_text(patch, encoding="utf-8")

        row = {
            "instance_id": args.instance,
            "model_name_or_path": f"e3_{args.model_tag}",
            "model_patch": patch,
        }
        pred_path.write_text(json.dumps(row, ensure_ascii=False) + "\n", encoding="utf-8")
    else:
        patch_path.write_text("", encoding="utf-8")
        pred_path.write_text("", encoding="utf-8")

    if has_diff and has_complete:
        outcome = "patch_produced_complete"
        primary_failure = ""
        repair_needed = "eval_required"
    elif has_diff and interrupted:
        outcome = "patch_produced_interrupted_no_submit"
        primary_failure = "no_complete_marker_or_manual_interrupt"
        repair_needed = "eval_required"
    elif has_diff:
        outcome = "patch_produced_no_complete_marker"
        primary_failure = "no_complete_marker"
        repair_needed = "eval_required"
    elif has_no_tool_warning:
        outcome = "no_tool_call_or_loop"
        primary_failure = "no_tool_call"
        repair_needed = "yes"
    else:
        outcome = "no_patch_produced"
        primary_failure = "no_patch"
        repair_needed = "yes"

    analysis = {
        "instance_id": args.instance,
        "batch": args.batch,
        "model_tag": args.model_tag,
        "run_exit": run_exit,
        "log_path": str(log_path),
        "traj_path": str(traj_path),
        "patch_path": str(patch_path),
        "prediction_path": str(pred_path),
        "has_patch": has_diff,
        "has_complete_marker": has_complete,
        "has_no_tool_warning": has_no_tool_warning,
        "interrupted": interrupted,
        "general_outcome": outcome,
        "primary_failure_type": primary_failure,
        "patch_line_count": len(patch.splitlines()) if patch else 0,
    }

    analysis_path.write_text(json.dumps(analysis, indent=2, ensure_ascii=False), encoding="utf-8")

    tracker_path = tables / "e3_next30_status_tracker.csv"
    if tracker_path.exists():
        df = pd.read_csv(tracker_path, dtype=str).fillna("")
        mask = df["instance_id"] == args.instance
        if mask.any():
            df.loc[mask, "e3_general_status"] = "completed"
            df.loc[mask, "general_outcome"] = outcome
            df.loc[mask, "primary_failure_type"] = primary_failure
            df.loc[mask, "failure_tags"] = "general_agent;mini_swe_agent;qwen3_8b"
            df.loc[mask, "traj_path"] = str(traj_path) if traj_path.exists() else ""
            df.loc[mask, "prediction_path"] = str(pred_path) if pred_path.exists() else ""
            df.loc[mask, "patch_path"] = str(patch_path) if patch_path.exists() else ""
            df.loc[mask, "resolved"] = ""
            df.loc[mask, "repair_needed"] = repair_needed
            df.loc[mask, "repair_attempts"] = ""
            df.loc[mask, "rs_v2_ready"] = "no"
            df.loc[mask, "notes"] = f"run_exit={run_exit}; complete_marker={has_complete}; patch_lines={analysis['patch_line_count']}"
            df.to_csv(tracker_path, index=False, encoding="utf-8", lineterminator="\n")

    print("ANALYSIS:")
    print(json.dumps(analysis, indent=2, ensure_ascii=False))

    print("\nPATCH_HEAD:")
    print("\n".join(patch.splitlines()[:40]) if patch else "NO PATCH")

    print("\nWRITTEN:")
    print(patch_path)
    print(pred_path)
    print(analysis_path)


if __name__ == "__main__":
    main()
