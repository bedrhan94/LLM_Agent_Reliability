#!/usr/bin/env python3
import argparse
import json
import re
import subprocess
from pathlib import Path

import pandas as pd

ROOT = Path("outputs/12_swebench_expanded")
TRACKER = ROOT / "e3_50_tables/e3_next30_status_tracker.csv"
STATE = ROOT / "e3_50_runs/current_work_item.json"

BOOTSTRAP_FILES = {
    "psf": "requests/models.py",
    "pydata": "xarray/core/formatting.py",
    "pylint-dev": "pylint/lint/run.py",
    "pytest-dev": "src/_pytest/pathlib.py",
    "scikit-learn": "sklearn/preprocessing/label.py",
    "sphinx-doc": "sphinx/ext/autodoc/typehints.py",
    "sympy": "sympy/functions/elementary/trigonometric.py",
    "django": "django/db/models/sql/compiler.py",
    "matplotlib": "lib/matplotlib/artist.py",
}


def sh(cmd, check=True, capture=False):
    print(f"\n$ {cmd}")
    if capture:
        return subprocess.check_output(cmd, shell=True, text=True)
    return subprocess.run(cmd, shell=True, text=True, check=check)


def slug(s):
    return re.sub(r"[^A-Za-z0-9]+", "_", s).strip("_").lower()


def split_instance(instance):
    owner, tail = instance.split("__", 1)
    return owner, tail


def image_name(instance):
    owner, tail = split_instance(instance)
    return f"swebench/sweb.eval.x86_64.{owner}_1776_{tail}:latest"


def container_name(instance):
    _, tail = split_instance(instance)
    return f"inspect_{slug(tail)}"


def load_tracker():
    return pd.read_csv(TRACKER, dtype=str).fillna("")


def get_next_instance(batch):
    df = load_tracker()
    b = df[df["batch"] == batch].copy()
    q = b[b["resolved"] != "true"].copy()
    if q.empty:
        return None
    return q.iloc[0]["instance_id"]


def dataset_details(instance):
    try:
        from datasets import load_dataset
        ds = load_dataset("princeton-nlp/SWE-bench_Lite", split="test")
        row = next(r for r in ds if r["instance_id"] == instance)
        return {
            "instance_id": row["instance_id"],
            "repo": row["repo"],
            "base_commit": row["base_commit"],
            "problem_statement": row["problem_statement"],
            "FAIL_TO_PASS": row["FAIL_TO_PASS"],
            "PASS_TO_PASS": row["PASS_TO_PASS"],
        }
    except Exception as e:
        return {"error": repr(e)}


def image_exists(img):
    out = sh("docker images --format '{{.Repository}}:{{.Tag}}'", capture=True)
    return img in out.splitlines()


def make_bootstrap_patch(instance):
    owner, _ = split_instance(instance)
    target = BOOTSTRAP_FILES.get(owner)
    if not target:
        raise SystemExit(f"No bootstrap file configured for owner: {owner}")

    patch_dir = ROOT / "e3_50_runs/inspect_bootstrap"
    patch_dir.mkdir(parents=True, exist_ok=True)

    patch_path = patch_dir / f"{instance}.bootstrap_noop.patch"
    pred_path = patch_dir / f"{instance}.bootstrap_noop.predictions.jsonl"

    # Bu patch bazı repolarda sadece image build/cache için kullanılıyor.
    # Hunk tutmazsa bile genellikle image build aşaması tamamlanmış oluyor.
    patch = f"""diff --git a/{target} b/{target}
--- a/{target}
+++ b/{target}
@@ -1,3 +1,4 @@
+# SWE-bench inspect bootstrap no-op patch.
"""

    patch_path.write_text(patch, encoding="utf-8")
    row = {
        "instance_id": instance,
        "model_name_or_path": f"inspect_bootstrap_{slug(instance)}",
        "model_patch": patch,
    }
    pred_path.write_text(json.dumps(row, ensure_ascii=False) + "\n", encoding="utf-8")
    return patch_path, pred_path


def ensure_image(instance):
    img = image_name(instance)
    if image_exists(img):
        print(f"IMAGE_READY: {img}")
        return img

    print(f"IMAGE_MISSING: {img}")
    print("Trying docker pull first...")
    pull = subprocess.run(f"docker pull {img}", shell=True, text=True)
    if pull.returncode == 0 and image_exists(img):
        print(f"IMAGE_READY_AFTER_PULL: {img}")
        return img

    print("Pull failed or unavailable. Bootstrapping image with SWE-bench cache_level=instance...")
    _, pred_path = make_bootstrap_patch(instance)

    run_id = f"inspect_bootstrap_{slug(instance)}"
    report_dir = ROOT / f"e3_50_reports/bootstrap/{instance}"
    report_dir.mkdir(parents=True, exist_ok=True)

    cmd = (
        "python -m swebench.harness.run_evaluation "
        "--dataset_name princeton-nlp/SWE-bench_Lite "
        "--split test "
        f"--instance_ids {instance} "
        f"--predictions_path {pred_path} "
        "--max_workers 1 "
        f"--run_id {run_id} "
        f"--report_dir {report_dir} "
        "--cache_level instance"
    )
    sh(cmd, check=False)

    if not image_exists(img):
        print("\nImage still not found by exact name. Docker images search:")
        sh(f"docker images -a --format 'table {{{{.Repository}}}}\\t{{{{.Tag}}}}\\t{{{{.ID}}}}\\t{{{{.Size}}}}' | grep -E '{instance.split('__',1)[1]}|{split_instance(instance)[0]}' || true", check=False)
        raise SystemExit(f"Image could not be prepared: {img}")

    print(f"IMAGE_READY_AFTER_BOOTSTRAP: {img}")
    return img


def start(args):
    instance = args.instance or get_next_instance(args.batch)
    if not instance:
        print(f"✅ No unresolved instances left in {args.batch}")
        return

    details = dataset_details(instance)
    img = ensure_image(instance)
    cname = container_name(instance)

    sh(f"docker rm -f {cname} 2>/dev/null || true", check=False)
    sh(f"docker run -d --name {cname} -w / --rm {img} sleep {args.sleep}")

    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps({
        "batch": args.batch,
        "instance_id": instance,
        "container": cname,
        "image": img,
    }, indent=2, ensure_ascii=False), encoding="utf-8")

    print("\n" + "=" * 80)
    print("CURRENT WORK ITEM")
    print("=" * 80)
    print(json.dumps({
        "batch": args.batch,
        "instance_id": instance,
        "container": cname,
        "image": img,
    }, indent=2, ensure_ascii=False))

    print("\n" + "=" * 80)
    print("DATASET DETAILS")
    print("=" * 80)
    for k in ["instance_id", "repo", "base_commit", "problem_statement", "FAIL_TO_PASS", "PASS_TO_PASS"]:
        if k in details:
            print("\n" + "-" * 40)
            print(k)
            print("-" * 40)
            v = details[k]
            if isinstance(v, (list, dict)):
                print(json.dumps(v, indent=2, ensure_ascii=False))
            else:
                print(v)

    print("\n" + "=" * 80)
    print("BASIC INSPECT")
    print("=" * 80)
    sh(f"docker exec {cname} bash -lc 'cd /testbed && git status --short && find . -maxdepth 2 -type f | head -80'", check=False)

    print("\n✅ Hazır kral.")
    print(f"Container: {cname}")
    print("Şimdi sadece patch komutunu uygulayacağız. Patch bittikten sonra:")
    print("python tools/e3_flow.py submit --note \"manual_repair_vX=...; swebench_resolved=True\"")


def current_state():
    if not STATE.exists():
        raise SystemExit("No current work item. Run: python tools/e3_flow.py start --batch batch_03")
    return json.loads(STATE.read_text(encoding="utf-8"))


def patch_from_container(cname, instance, tag):
    patch_dir = ROOT / "e3_50_runs" / current_state()["batch"] / "manual_repairs"
    patch_dir.mkdir(parents=True, exist_ok=True)
    patch_path = patch_dir / f"{instance}.{tag}.patch"

    cmd = f"docker exec {cname} bash -lc 'cd /testbed && git diff -- . \":!*/tests/*\"'"
    patch = sh(cmd, capture=True)
    patch_path.write_text(patch, encoding="utf-8")

    if not patch.strip():
        raise SystemExit("Patch empty. Container içinde değişiklik yok.")

    if "tests/" in patch or "/tests/" in patch:
        raise SystemExit("Patch contains tests/. Source-only patch bekliyoruz.")

    return patch_path


def write_prediction(instance, patch_path, tag, batch):
    patch = patch_path.read_text(encoding="utf-8", errors="replace")

    pred_dir = ROOT / f"e3_50_runs/{batch}/manual_predictions"
    pred_dir.mkdir(parents=True, exist_ok=True)

    pred_path = pred_dir / f"{instance}.{tag}.predictions.jsonl"
    model = f"e3_manual_repaired_{tag}"
    run_id = f"e3_{batch}_{tag}"

    row = {
        "instance_id": instance,
        "model_name_or_path": model,
        "model_patch": patch,
    }
    pred_path.write_text(json.dumps(row, ensure_ascii=False) + "\n", encoding="utf-8")
    return pred_path, model, run_id


def mark_resolved(batch, instance, tag, attempts, note, root_report):
    df = load_tracker()
    mask = df["instance_id"] == instance
    if not mask.any():
        raise SystemExit(f"Tracker row not found: {instance}")

    report_dir = ROOT / f"e3_50_reports/{batch}/{instance}"
    report_dir.mkdir(parents=True, exist_ok=True)
    copied = report_dir / root_report.name
    copied.write_text(root_report.read_text(encoding="utf-8"), encoding="utf-8")

    df.loc[mask, "resolved"] = "true"
    df.loc[mask, "repair_needed"] = "no"
    df.loc[mask, "repair_attempts"] = str(attempts)
    df.loc[mask, "rs_v2_ready"] = "yes"
    df.loc[mask, "eval_report_path"] = str(copied)

    old_notes = df.loc[mask, "notes"].astype(str)
    df.loc[mask, "notes"] = old_notes.where(
        old_notes.str.contains(note, regex=False),
        old_notes + " | " + note,
    )

    df.to_csv(TRACKER, index=False, encoding="utf-8")

    b = df[df["batch"] == batch].copy()
    print("\n✅ MARKED RESOLVED")
    print("INSTANCE:", instance)
    print("REPORT:", copied)
    print("BATCH_PROGRESS:", int((b["resolved"] == "true").sum()), "/", len(b))


def print_failure(batch, instance, tag):
    model = f"e3_manual_repaired_{tag}"
    run_id = f"e3_{batch}_{tag}"
    base = Path("logs/run_evaluation") / run_id / model / instance
    test_output = base / "test_output.txt"

    print("\n❌ UNRESOLVED. FAILURE BODY:")
    if not test_output.exists():
        print("test_output not found:", test_output)
        return

    text = test_output.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if "FAILURES" in line or "ERRORS" in line:
            start = max(0, i - 30)
            end = min(len(lines), i + 500)
            print("\n".join(f"{n+1}: {lines[n]}" for n in range(start, end)))
            break
    else:
        print("\n".join(lines[-250:]))


def submit(args):
    st = current_state()
    batch = st["batch"]
    instance = st["instance_id"]
    cname = st["container"]

    tag = args.tag or f"{slug(instance)}_manual_v{args.attempts}"
    patch_path = patch_from_container(cname, instance, tag)
    pred_path, model, run_id = write_prediction(instance, patch_path, tag, batch)

    report_dir = ROOT / f"e3_50_reports/{batch}/{instance}"
    report_dir.mkdir(parents=True, exist_ok=True)

    cmd = (
        "python -m swebench.harness.run_evaluation "
        "--dataset_name princeton-nlp/SWE-bench_Lite "
        "--split test "
        f"--instance_ids {instance} "
        f"--predictions_path {pred_path} "
        "--max_workers 1 "
        f"--run_id {run_id} "
        f"--report_dir {report_dir} "
        "--cache_level instance"
    )
    sh(cmd)

    root_report = Path(f"{model}.{run_id}.json")
    if not root_report.exists():
        raise SystemExit(f"Root report not found: {root_report}")

    data = json.loads(root_report.read_text(encoding="utf-8"))
    print("\nROOT SUMMARY:")
    print(json.dumps(data, indent=2, ensure_ascii=False))

    if int(data.get("resolved_instances", 0)) == 1:
        note = args.note or f"manual_repair_v{args.attempts}={tag}; swebench_resolved=True"
        mark_resolved(batch, instance, tag, args.attempts, note, root_report)
    else:
        print_failure(batch, instance, tag)


def status(args):
    df = load_tracker()
    b = df[df["batch"] == args.batch].copy()
    cols = ["instance_id", "repo", "resolved", "repair_needed", "repair_attempts", "rs_v2_ready", "notes"]
    cols = [c for c in cols if c in b.columns]
    print(b[cols].to_string(index=False))
    print("\nSUMMARY:")
    print("resolved:", int((b["resolved"] == "true").sum()), "/", len(b))


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("start")
    p.add_argument("--batch", required=True)
    p.add_argument("--instance")
    p.add_argument("--sleep", default="8h")
    p.set_defaults(func=start)

    p = sub.add_parser("submit")
    p.add_argument("--tag")
    p.add_argument("--attempts", type=int, default=1)
    p.add_argument("--note")
    p.set_defaults(func=submit)

    p = sub.add_parser("status")
    p.add_argument("--batch", required=True)
    p.set_defaults(func=status)

    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
