# -*- coding: utf-8 -*-
from pathlib import Path
import pandas as pd

tracker_path = Path("outputs/12_swebench_expanded/e3_50_tables/e3_next30_status_tracker.csv")
base = Path("outputs/12_swebench_expanded/e3_50_runs/batch_01")

df = pd.read_csv(tracker_path, dtype=str).fillna("")

batch_mask = df["batch"] == "batch_01"

def clear_row(idx, status="pending", outcome="", primary="", repair_needed=""):
    cols = [
        "general_outcome", "primary_failure_type", "failure_tags",
        "traj_path", "prediction_path", "patch_path", "eval_report_path",
        "resolved", "repair_needed", "repair_attempts", "rs_v2_ready", "notes"
    ]
    df.loc[idx, "e3_general_status"] = status
    for c in cols:
        df.loc[idx, c] = ""
    if outcome:
        df.loc[idx, "general_outcome"] = outcome
    if primary:
        df.loc[idx, "primary_failure_type"] = primary
    if repair_needed:
        df.loc[idx, "repair_needed"] = repair_needed

def set_completed_no_patch(idx, instance, outcome, primary, note):
    safe = instance.replace("/", "_").replace(":", "_")
    log_path = base / "raw_logs" / f"{safe}.qwen3_8b_general.log"
    traj_path = base / "raw_trajs" / f"{safe}.qwen3_8b_general.traj.json"
    patch_path = base / "patches" / f"{safe}.qwen3_8b_general.patch"
    pred_path = base / "predictions" / f"{safe}.qwen3_8b_general.predictions.jsonl"

    df.loc[idx, "e3_general_status"] = "completed"
    df.loc[idx, "general_outcome"] = outcome
    df.loc[idx, "primary_failure_type"] = primary
    df.loc[idx, "failure_tags"] = "general_agent;mini_swe_agent;qwen3_8b"
    df.loc[idx, "traj_path"] = str(traj_path) if traj_path.exists() else ""
    df.loc[idx, "prediction_path"] = str(pred_path) if pred_path.exists() else ""
    df.loc[idx, "patch_path"] = str(patch_path) if patch_path.exists() else ""
    df.loc[idx, "resolved"] = "false"
    df.loc[idx, "repair_needed"] = "targeted_repair_required"
    df.loc[idx, "rs_v2_ready"] = "yes"
    df.loc[idx, "notes"] = note

for idx, row in df[batch_mask].iterrows():
    instance = row["instance_id"]
    safe = instance.replace("/", "_").replace(":", "_")

    log_path = base / "raw_logs" / f"{safe}.qwen3_8b_general.log"
    patch_path = base / "patches" / f"{safe}.qwen3_8b_general.patch"
    pred_path = base / "predictions" / f"{safe}.qwen3_8b_general.predictions.jsonl"

    log_text = log_path.read_text(encoding="utf-8", errors="replace") if log_path.exists() else ""
    patch_text = patch_path.read_text(encoding="utf-8", errors="replace") if patch_path.exists() else ""

    # 1) Django 10914 eval ile resolved olarak kilitli.
    if instance == "django__django-10914":
        df.loc[idx, "e3_general_status"] = "completed"
        df.loc[idx, "general_outcome"] = "patch_produced_interrupted_no_submit"
        df.loc[idx, "primary_failure_type"] = "no_complete_marker_or_manual_interrupt"
        df.loc[idx, "failure_tags"] = "general_agent;mini_swe_agent;qwen3_8b"
        df.loc[idx, "traj_path"] = "outputs/12_swebench_expanded/e3_50_runs/batch_01/raw_trajs/django__django-10914.qwen3_8b_general.traj.json"
        df.loc[idx, "prediction_path"] = "outputs/12_swebench_expanded/e3_50_runs/batch_01/predictions/django__django-10914.qwen3_8b_general.predictions.jsonl"
        df.loc[idx, "patch_path"] = "outputs/12_swebench_expanded/e3_50_runs/batch_01/patches/django__django-10914.qwen3_8b_general.patch"
        df.loc[idx, "eval_report_path"] = "outputs/12_swebench_expanded/e3_50_reports/batch_01/django__django-10914/e3_qwen3_8b_general.e3_batch01_django10914_qwen3_general.json"
        df.loc[idx, "resolved"] = "true"
        df.loc[idx, "repair_needed"] = "no"
        df.loc[idx, "rs_v2_ready"] = "yes"
        df.loc[idx, "notes"] = "run_exit=1; complete_marker=False; patch_lines=13; eval_run_id=e3_batch01_django10914_qwen3_general; swebench_resolved=True"
        continue

    # 2) Matplotlib 18869 patch kirli: Django diff bulaşmış.
    if instance == "matplotlib__matplotlib-18869" and "django/conf/global_settings.py" in patch_text:
        # Kirli patch/prediction dosyasını arşivle, aktif patch'i boşalt.
        bad_dir = base / "bad_artifacts"
        bad_dir.mkdir(parents=True, exist_ok=True)

        if patch_path.exists():
            patch_path.rename(bad_dir / patch_path.name.replace(".patch", ".stale_wrong_instance.patch"))
        if pred_path.exists():
            pred_path.rename(bad_dir / pred_path.name.replace(".predictions.jsonl", ".stale_wrong_instance.predictions.jsonl"))

        df.loc[idx, "e3_general_status"] = "pending_rerun"
        df.loc[idx, "general_outcome"] = "stale_wrong_instance_patch_contamination"
        df.loc[idx, "primary_failure_type"] = "artifact_contamination"
        df.loc[idx, "failure_tags"] = "artifact_hygiene;wrong_instance_patch"
        df.loc[idx, "traj_path"] = row.get("traj_path", "")
        df.loc[idx, "prediction_path"] = ""
        df.loc[idx, "patch_path"] = ""
        df.loc[idx, "eval_report_path"] = ""
        df.loc[idx, "resolved"] = ""
        df.loc[idx, "repair_needed"] = "rerun_general"
        df.loc[idx, "rs_v2_ready"] = "no"
        df.loc[idx, "notes"] = "matplotlib row had stale django/conf/global_settings.py patch; archived and set pending_rerun"
        continue

    # 3) PSF gerçekten run olmuş ve no-tool/no-progress loop var.
    if instance == "psf__requests-2674":
        set_completed_no_patch(
            idx,
            instance,
            "no_tool_call_or_loop",
            "no_tool_call",
            "general run produced no patch; repeated no-progress/no-tool-call loop"
        )
        continue

    # 4) PyData log sadece container başlangıcında kalmış; tekrar koşturulmalı.
    if instance == "pydata__xarray-3364":
        df.loc[idx, "e3_general_status"] = "pending_rerun"
        df.loc[idx, "general_outcome"] = "early_abort_no_agent_steps"
        df.loc[idx, "primary_failure_type"] = "infra_or_container_start_abort"
        df.loc[idx, "failure_tags"] = "general_agent;early_abort"
        df.loc[idx, "traj_path"] = row.get("traj_path", "")
        df.loc[idx, "prediction_path"] = ""
        df.loc[idx, "patch_path"] = ""
        df.loc[idx, "resolved"] = ""
        df.loc[idx, "repair_needed"] = "rerun_general"
        df.loc[idx, "rs_v2_ready"] = "no"
        df.loc[idx, "notes"] = "log exists but no agent steps were recorded; set pending_rerun"
        continue

    # 5) Diğerleri hiç koşmadıysa pending'e geri al.
    if not log_path.exists() or log_path.stat().st_size == 0:
        clear_row(idx, status="pending")
        continue

    # 6) Log var ama patch yoksa completed failure.
    if log_path.exists() and "mini-swe-agent (step" in log_text and (not patch_text.strip()):
        set_completed_no_patch(
            idx,
            instance,
            "no_patch_produced",
            "no_patch",
            "general run completed/advanced but no patch was extracted"
        )
        continue

df.to_csv(tracker_path, index=False, encoding="utf-8", lineterminator="\n")

print("REPAIRED_TRACKER:", tracker_path)

b = df[df["batch"] == "batch_01"].copy()
print("\nBATCH_01 STATUS COUNTS:")
print(b["e3_general_status"].replace("", "EMPTY").value_counts(dropna=False).to_string())

print("\nGENERAL OUTCOME COUNTS:")
print(b["general_outcome"].replace("", "EMPTY").value_counts(dropna=False).to_string())

print("\nRESOLVED COUNTS:")
print(b["resolved"].replace("", "EMPTY").value_counts(dropna=False).to_string())

print("\nROWS:")
print(b[["instance_id", "e3_general_status", "general_outcome", "primary_failure_type", "resolved", "repair_needed"]].to_string(index=False))
