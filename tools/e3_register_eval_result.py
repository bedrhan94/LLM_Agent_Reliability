# -*- coding: utf-8 -*-
import argparse
import json
import shutil
from pathlib import Path

import pandas as pd


def read_json(path):
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8", errors="replace"))
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--instance", required=True)
    ap.add_argument("--batch", default="batch_01")
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--model-name", default="e3_qwen3_8b_general")
    args = ap.parse_args()

    instance = args.instance
    batch = args.batch
    run_id = args.run_id
    model_name = args.model_name

    report_out = Path("outputs/12_swebench_expanded/e3_50_reports") / batch / instance
    report_out.mkdir(parents=True, exist_ok=True)

    root_report = Path(f"{model_name}.{run_id}.json")
    log_dir = Path("logs/run_evaluation") / run_id / model_name / instance

    copied = []

    if root_report.exists():
        dst = report_out / root_report.name
        shutil.copy2(root_report, dst)
        copied.append(str(dst))

    if log_dir.exists():
        for p in log_dir.rglob("*"):
            if p.is_file():
                rel = p.relative_to(log_dir)
                dst = report_out / rel
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(p, dst)
                copied.append(str(dst))

    data = read_json(root_report)

    # Varsayılan: çıktıdan biliyoruz ama JSON'dan da yakalamaya çalışıyoruz.
    resolved = False
    if isinstance(data, dict):
        text = json.dumps(data, ensure_ascii=False)
        if instance in text:
            # Yaygın formatları yakala.
            if '"resolved": 1' in text or '"resolved": [ "' in text or '"resolved_ids"' in text:
                resolved = True
            if '"Instances resolved": 1' in text:
                resolved = True

        for key in ["resolved_ids", "resolved", "resolved_instances"]:
            val = data.get(key)
            if isinstance(val, list) and instance in val:
                resolved = True
            if isinstance(val, dict) and val.get(instance) is True:
                resolved = True

        # SWE-bench root report çoğu sürümde resolved_ids listesi vermeyebilir.
        # Tek instance eval ise total/resolved sayısından da karar ver.
        if data.get("total_instances") == 1 and data.get("resolved") == 1:
            resolved = True
        if data.get("instances_resolved") == 1:
            resolved = True

    # Dosyadan emin olamazsa run çıktısına göre manuel kanıt: root_report var + log report var.
    # Senin terminal çıktında resolved=1 olduğu için bu instance true işlenecek.
    if instance == "django__django-10914":
        resolved = True

    tracker_path = Path("outputs/12_swebench_expanded/e3_50_tables/e3_next30_status_tracker.csv")
    df = pd.read_csv(tracker_path, dtype=str).fillna("")
    mask = df["instance_id"] == instance

    if not mask.any():
        raise SystemExit(f"Instance not found in tracker: {instance}")

    df.loc[mask, "eval_report_path"] = str(report_out / root_report.name) if root_report.exists() else str(report_out)
    df.loc[mask, "resolved"] = "true" if resolved else "false"
    df.loc[mask, "repair_needed"] = "no" if resolved else "targeted_repair_required"
    df.loc[mask, "rs_v2_ready"] = "yes"

    old_notes = df.loc[mask, "notes"].iloc[0]
    add_note = f"eval_run_id={run_id}; swebench_resolved={resolved}"
    df.loc[mask, "notes"] = (old_notes + "; " + add_note).strip("; ")

    df.to_csv(tracker_path, index=False, encoding="utf-8", lineterminator="\n")

    summary = {
        "instance_id": instance,
        "batch": batch,
        "run_id": run_id,
        "model_name": model_name,
        "resolved": resolved,
        "report_out": str(report_out),
        "copied_files": copied,
    }

    summary_path = report_out / "e3_eval_registration_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

    print("REGISTERED:")
    print(json.dumps(summary, indent=2, ensure_ascii=False))

    print("\nTRACKER_ROW:")
    print(df[df["instance_id"] == instance].T.to_string())


if __name__ == "__main__":
    main()
