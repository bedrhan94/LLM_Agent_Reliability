# -*- coding: utf-8 -*-
from pathlib import Path
import pandas as pd

tracker = Path("outputs/12_swebench_expanded/e3_50_tables/e3_next30_status_tracker.csv")
base = Path("outputs/12_swebench_expanded/e3_50_runs/batch_01")

df = pd.read_csv(tracker, dtype=str).fillna("")

def safe_id(instance):
    return instance.replace("/", "_").replace(":", "_")

def read(path):
    return path.read_text(encoding="utf-8", errors="replace") if path.exists() else ""

def set_row(mask, **kwargs):
    for k, v in kwargs.items():
        df.loc[mask, k] = v

for idx, row in df[df["batch"] == "batch_01"].iterrows():
    inst = row["instance_id"]
    sid = safe_id(inst)

    log_path = base / "raw_logs" / f"{sid}.qwen3_8b_general.log"
    traj_path = base / "raw_trajs" / f"{sid}.qwen3_8b_general.traj.json"
    patch_path = base / "patches" / f"{sid}.qwen3_8b_general.patch"
    pred_path = base / "predictions" / f"{sid}.qwen3_8b_general.predictions.jsonl"

    log = read(log_path)
    patch = read(patch_path)
    mask = df["instance_id"] == inst

    # Django 10914 resolved olarak sabit.
    if inst == "django__django-10914":
        set_row(
            mask,
            e3_general_status="completed",
            general_outcome="patch_produced_interrupted_no_submit",
            primary_failure_type="no_complete_marker_or_manual_interrupt",
            failure_tags="general_agent;mini_swe_agent;qwen3_8b",
            traj_path=str(traj_path) if traj_path.exists() else "",
            prediction_path=str(pred_path) if pred_path.exists() else "",
            patch_path=str(patch_path) if patch_path.exists() else "",
            eval_report_path="outputs/12_swebench_expanded/e3_50_reports/batch_01/django__django-10914/e3_qwen3_8b_general.e3_batch01_django10914_qwen3_general.json",
            resolved="true",
            repair_needed="no",
            rs_v2_ready="yes",
            notes="run_exit=1; complete_marker=False; patch_lines=13; eval_run_id=e3_batch01_django10914_qwen3_general; swebench_resolved=True",
        )
        continue

    # Hiç log yoksa koşmamış demektir.
    if not log_path.exists() or log_path.stat().st_size == 0:
        set_row(
            mask,
            e3_general_status="pending",
            general_outcome="",
            primary_failure_type="",
            failure_tags="",
            traj_path="",
            prediction_path="",
            patch_path="",
            eval_report_path="",
            resolved="",
            repair_needed="",
            rs_v2_ready="",
            notes="",
        )
        continue

    has_patch = bool(patch.strip()) and "diff --git" in patch
    git_diff_count = log.count("git diff")
    no_tool_count = log.count("No tool calls found in the response")
    has_agent_step = "mini-swe-agent (step" in log

    # Kirli Django patch başka instance'a bulaşmışsa aktif patch sayma.
    if inst != "django__django-10914" and "django/conf/global_settings.py" in patch:
        bad_dir = base / "bad_artifacts"
        bad_dir.mkdir(parents=True, exist_ok=True)
        if patch_path.exists():
            patch_path.rename(bad_dir / f"{sid}.stale_wrong_instance.patch")
        if pred_path.exists():
            pred_path.rename(bad_dir / f"{sid}.stale_wrong_instance.predictions.jsonl")
        has_patch = False
        patch = ""

    if has_patch:
        set_row(
            mask,
            e3_general_status="completed",
            general_outcome="patch_produced_no_eval_yet",
            primary_failure_type="",
            failure_tags="general_agent;mini_swe_agent;qwen3_8b;patch_produced",
            traj_path=str(traj_path) if traj_path.exists() else "",
            prediction_path=str(pred_path) if pred_path.exists() else "",
            patch_path=str(patch_path) if patch_path.exists() else "",
            resolved="",
            repair_needed="eval_required",
            rs_v2_ready="no",
            notes=f"patch_lines={len(patch.splitlines())}; eval_required",
        )
        continue

    if has_agent_step and git_diff_count >= 3:
        outcome = "empty_diff_loop"
        primary = "empty_diff_loop"
        tags = "general_agent;mini_swe_agent;qwen3_8b;empty_diff;no_progress"
        if no_tool_count:
            tags += ";no_tool_warning"
        note = f"git_diff_count={git_diff_count}; no_tool_warning_count={no_tool_count}; no patch produced"
    elif has_agent_step and no_tool_count:
        outcome = "no_tool_call_or_loop"
        primary = "no_tool_call"
        tags = "general_agent;mini_swe_agent;qwen3_8b;no_tool_call;no_progress"
        note = f"no_tool_warning_count={no_tool_count}; no patch produced"
    elif not has_agent_step:
        outcome = "early_abort_no_agent_steps"
        primary = "infra_or_container_start_abort"
        tags = "general_agent;mini_swe_agent;qwen3_8b;early_abort"
        note = "log exists but no mini-swe-agent steps recorded; rerun may be needed"
    else:
        outcome = "no_patch_produced"
        primary = "no_patch"
        tags = "general_agent;mini_swe_agent;qwen3_8b;no_patch"
        note = "agent ran but no patch extracted"

    # Early abort'u yeniden koşulabilir bırak, diğerlerini failure olarak tamamla.
    if outcome == "early_abort_no_agent_steps":
        status = "pending_rerun"
        resolved = ""
        repair_needed = "rerun_general"
        rs_ready = "no"
    else:
        status = "completed"
        resolved = "false"
        repair_needed = "targeted_repair_required"
        rs_ready = "yes"

    set_row(
        mask,
        e3_general_status=status,
        general_outcome=outcome,
        primary_failure_type=primary,
        failure_tags=tags,
        traj_path=str(traj_path) if traj_path.exists() else "",
        prediction_path=str(pred_path) if pred_path.exists() else "",
        patch_path=str(patch_path) if patch_path.exists() else "",
        eval_report_path="",
        resolved=resolved,
        repair_needed=repair_needed,
        rs_v2_ready=rs_ready,
        notes=note,
    )

df.to_csv(tracker, index=False, encoding="utf-8", lineterminator="\n")

b = df[df["batch"] == "batch_01"].copy()

print("BATCH_01 STATUS COUNTS:")
print(b["e3_general_status"].replace("", "EMPTY").value_counts().to_string())

print("\nGENERAL OUTCOME COUNTS:")
print(b["general_outcome"].replace("", "EMPTY").value_counts().to_string())

print("\nRESOLVED COUNTS:")
print(b["resolved"].replace("", "EMPTY").value_counts().to_string())

print("\nROWS:")
print(b[["instance_id", "e3_general_status", "general_outcome", "primary_failure_type", "resolved", "repair_needed"]].to_string(index=False))
