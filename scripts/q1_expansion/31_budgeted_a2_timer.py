from pathlib import Path
import argparse
import json
import subprocess
import sys
from datetime import datetime

ROOT = Path.cwd()
RUN = ROOT / "outputs" / "23_budgeted_a2_rerun_pilot"
TIMER_DIR = RUN / "_timers"
TIMER_DIR.mkdir(parents=True, exist_ok=True)

def safe_name(s):
    return "".join(c if c.isalnum() or c in "._-" else "_" for c in s)

def timer_path(instance_id):
    return TIMER_DIR / f"{safe_name(instance_id)}.json"

def parse_time(s):
    return datetime.fromisoformat(s)

def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_start = sub.add_parser("start")
    p_start.add_argument("--instance_id", required=True)
    p_start.add_argument("--notes", default="")

    p_stop = sub.add_parser("stop")
    p_stop.add_argument("--instance_id", required=True)
    p_stop.add_argument("--intervention_type", required=True, choices=[
        "failure_inspection",
        "localization_guidance",
        "prompt_refinement",
        "targeted_patch_construction",
        "validation_and_submission",
        "other",
    ])
    p_stop.add_argument("--patch_author_source", required=True, choices=[
        "model_only",
        "human_only",
        "mixed_model_human",
        "no_patch",
        "unknown",
    ])
    p_stop.add_argument("--human_role", required=True, choices=[
        "failure_analyst",
        "prompt_designer",
        "patch_editor",
        "validator",
        "mixed",
    ])
    p_stop.add_argument("--model_name", default="qwen3_8b")
    p_stop.add_argument("--temperature", default="")
    p_stop.add_argument("--seed", default="")
    p_stop.add_argument("--prompt_or_action_summary", required=True)
    p_stop.add_argument("--files_inspected", default="")
    p_stop.add_argument("--files_modified", default="")
    p_stop.add_argument("--local_test_command", default="")
    p_stop.add_argument("--local_test_result", default="")
    p_stop.add_argument("--swebench_eval_command", default="")
    p_stop.add_argument("--swebench_resolved", default="not_run", choices=["", "true", "false", "not_run"])
    p_stop.add_argument("--patch_path", default="")
    p_stop.add_argument("--trajectory_path", default="")
    p_stop.add_argument("--notes", default="")

    args = ap.parse_args()
    tp = timer_path(args.instance_id)

    if args.cmd == "start":
        if tp.exists():
            old = json.loads(tp.read_text(encoding="utf-8"))
            print("TIMER_ALREADY_EXISTS")
            print("Started at:", old.get("start_time"))
            print("Stop it first or delete:", tp)
            return

        data = {
            "instance_id": args.instance_id,
            "start_time": datetime.now().isoformat(timespec="seconds"),
            "notes": args.notes,
        }
        tp.write_text(json.dumps(data, indent=2), encoding="utf-8")
        print("TIMER_STARTED")
        print("instance_id:", args.instance_id)
        print("start_time:", data["start_time"])
        print("timer_file:", tp)
        return

    if args.cmd == "stop":
        if not tp.exists():
            raise SystemExit(f"No active timer found for {args.instance_id}. Start first.")

        data = json.loads(tp.read_text(encoding="utf-8"))
        start = parse_time(data["start_time"])
        end = datetime.now()
        elapsed_minutes = round((end - start).total_seconds() / 60.0, 2)

        cmd = [
            sys.executable,
            "scripts/q1_expansion/28_log_budgeted_a2_attempt.py",
            "--instance_id", args.instance_id,
            "--intervention_type", args.intervention_type,
            "--patch_author_source", args.patch_author_source,
            "--human_role", args.human_role,
            "--elapsed_minutes", str(elapsed_minutes),
            "--model_name", args.model_name,
            "--temperature", args.temperature,
            "--seed", args.seed,
            "--prompt_or_action_summary", args.prompt_or_action_summary,
            "--files_inspected", args.files_inspected,
            "--files_modified", args.files_modified,
            "--local_test_command", args.local_test_command,
            "--local_test_result", args.local_test_result,
            "--swebench_eval_command", args.swebench_eval_command,
            "--swebench_resolved", args.swebench_resolved,
            "--patch_path", args.patch_path,
            "--trajectory_path", args.trajectory_path,
            "--notes", args.notes,
        ]

        subprocess.run(cmd, check=True)
        tp.unlink()

        print("TIMER_STOPPED_AND_LOGGED")
        print("instance_id:", args.instance_id)
        print("elapsed_minutes:", elapsed_minutes)
        print("start_time:", start.isoformat(timespec="seconds"))
        print("end_time:", end.isoformat(timespec="seconds"))

if __name__ == "__main__":
    main()
