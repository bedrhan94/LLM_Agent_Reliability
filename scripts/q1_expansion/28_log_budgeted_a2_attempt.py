from pathlib import Path
import argparse
import csv
from datetime import datetime

ROOT = Path.cwd()
RUN = ROOT / "outputs" / "23_budgeted_a2_rerun_pilot"
TARGETS = RUN / "budgeted_a2_pilot10_targets.csv"
LOG = RUN / "budgeted_a2_attempt_log.csv"

FIELDS = [
    "timestamp_start",
    "timestamp_end",
    "elapsed_minutes",
    "pilot_order",
    "instance_id",
    "attempt_index",
    "intervention_type",
    "patch_author_source",
    "human_role",
    "model_name",
    "temperature",
    "seed",
    "prompt_or_action_summary",
    "files_inspected",
    "files_modified",
    "local_test_command",
    "local_test_result",
    "swebench_eval_command",
    "swebench_resolved",
    "patch_path",
    "trajectory_path",
    "notes",
]

def read_targets():
    with TARGETS.open("r", encoding="utf-8", errors="replace", newline="") as f:
        return list(csv.DictReader(f))

def read_log():
    if not LOG.exists():
        return []
    with LOG.open("r", encoding="utf-8", errors="replace", newline="") as f:
        return list(csv.DictReader(f))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--instance_id", required=True)
    ap.add_argument("--intervention_type", required=True, choices=[
        "failure_inspection",
        "localization_guidance",
        "prompt_refinement",
        "targeted_patch_construction",
        "validation_and_submission",
        "other",
    ])
    ap.add_argument("--patch_author_source", required=True, choices=[
        "model_only",
        "human_only",
        "mixed_model_human",
        "no_patch",
        "unknown",
    ])
    ap.add_argument("--human_role", required=True, choices=[
        "failure_analyst",
        "prompt_designer",
        "patch_editor",
        "validator",
        "mixed",
    ])
    ap.add_argument("--elapsed_minutes", required=True, type=float)
    ap.add_argument("--model_name", default="qwen3_8b")
    ap.add_argument("--temperature", default="")
    ap.add_argument("--seed", default="")
    ap.add_argument("--prompt_or_action_summary", default="")
    ap.add_argument("--files_inspected", default="")
    ap.add_argument("--files_modified", default="")
    ap.add_argument("--local_test_command", default="")
    ap.add_argument("--local_test_result", default="")
    ap.add_argument("--swebench_eval_command", default="")
    ap.add_argument("--swebench_resolved", default="", choices=["", "true", "false", "not_run"])
    ap.add_argument("--patch_path", default="")
    ap.add_argument("--trajectory_path", default="")
    ap.add_argument("--notes", default="")
    args = ap.parse_args()

    targets = read_targets()
    target_by_id = {r["instance_id"]: r for r in targets}
    if args.instance_id not in target_by_id:
        raise SystemExit(f"Instance not in pilot targets: {args.instance_id}")

    existing = [r for r in read_log() if r.get("instance_id") == args.instance_id]
    attempt_index = len(existing) + 1

    now = datetime.now()
    start = now.isoformat(timespec="seconds")
    end = now.isoformat(timespec="seconds")

    row = {
        "timestamp_start": start,
        "timestamp_end": end,
        "elapsed_minutes": f"{args.elapsed_minutes:.2f}",
        "pilot_order": target_by_id[args.instance_id]["pilot_order"],
        "instance_id": args.instance_id,
        "attempt_index": attempt_index,
        "intervention_type": args.intervention_type,
        "patch_author_source": args.patch_author_source,
        "human_role": args.human_role,
        "model_name": args.model_name,
        "temperature": args.temperature,
        "seed": args.seed,
        "prompt_or_action_summary": args.prompt_or_action_summary,
        "files_inspected": args.files_inspected,
        "files_modified": args.files_modified,
        "local_test_command": args.local_test_command,
        "local_test_result": args.local_test_result,
        "swebench_eval_command": args.swebench_eval_command,
        "swebench_resolved": args.swebench_resolved,
        "patch_path": args.patch_path,
        "trajectory_path": args.trajectory_path,
        "notes": args.notes,
    }

    write_header = not LOG.exists() or LOG.stat().st_size == 0
    with LOG.open("a", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if write_header:
            w.writeheader()
        w.writerow(row)

    print("LOGGED")
    print("instance_id:", args.instance_id)
    print("attempt_index:", attempt_index)
    print("elapsed_minutes:", row["elapsed_minutes"])
    print("swebench_resolved:", args.swebench_resolved)

if __name__ == "__main__":
    main()
