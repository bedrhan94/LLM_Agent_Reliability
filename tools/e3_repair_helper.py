#!/usr/bin/env python3
import argparse
import json
import re
import shutil
import subprocess
from pathlib import Path

import pandas as pd

ROOT = Path("outputs/12_swebench_expanded")
TRACKER = ROOT / "e3_50_tables/e3_next30_status_tracker.csv"


def sh(cmd, check=True):
    print(f"\n$ {cmd}")
    return subprocess.run(cmd, shell=True, text=True, check=check)


def read_text(path):
    return Path(path).read_text(encoding="utf-8", errors="replace")


def slugify(s):
    return re.sub(r"[^A-Za-z0-9]+", "_", s).strip("_").lower()


def instance_tail(instance):
    return instance.split("__", 1)[1] if "__" in instance else instance


def container_name(instance):
    tail = instance_tail(instance)
    return "inspect_" + slugify(tail)


def image_regex(instance):
    tail = instance_tail(instance)
    if "-" in tail:
        repo_key, issue = tail.rsplit("-", 1)
        return rf"sweb\.eval\.x86_64.*{re.escape(repo_key)}.*{re.escape(issue)}"


def image_candidates(instance):
    """Return likely SWE-bench evaluation image names for an instance."""
    if "__" not in instance:
        return []
    owner, tail = instance.split("__", 1)
    repo_key = tail.rsplit("-", 1)[0] if "-" in tail else tail
    return [
        f"swebench/sweb.eval.x86_64.{repo_key}_1776_{tail}:latest",
        f"swebench/sweb.eval.x86_64.{owner}_1776_{tail}:latest",
    ]
    return rf"sweb\.eval\.x86_64.*{re.escape(tail)}"


def load_tracker():
    if not TRACKER.exists():
        raise SystemExit(f"Tracker not found: {TRACKER}")
    return pd.read_csv(TRACKER, dtype=str).fillna("")


def cmd_status(args):
    df = load_tracker()
    b = df[df["batch"] == args.batch].copy()

    cols = ["instance_id", "repo", "resolved", "repair_needed", "repair_attempts", "rs_v2_ready", "notes"]
    existing = [c for c in cols if c in b.columns]

    print(b[existing].to_string(index=False))

    print("\nSUMMARY:")
    print("batch:", args.batch)
    print("total:", len(b))
    print("resolved true:", int((b["resolved"] == "true").sum()))
    print("remaining:", int((b["resolved"] != "true").sum()))
    print("targeted remaining:", int(((b["resolved"] != "true") & (b["repair_needed"] == "targeted_repair_required")).sum()))


def cmd_next(args):
    df = load_tracker()
    b = df[df["batch"] == args.batch].copy()
    # Öncelik targeted_repair_required olanlarda.
    q = b[
        (b["resolved"] != "true")
        & (b["repair_needed"] == "targeted_repair_required")
    ].copy()

    # Batch yeni başladıysa repair_needed boş olabilir; o zaman unresolved olanları sıraya al.
    if q.empty:
        q = b[b["resolved"] != "true"].copy()

    cols = ["instance_id", "repo", "primary_failure_type", "general_outcome", "notes"]
    existing = [c for c in cols if c in q.columns]

    if q.empty:
        print(f"✅ {args.batch}: targeted repair queue empty.")
        return

    print("NEXT TARGETS:")
    print(q[existing].head(args.limit).to_string(index=False))

    iid = args.instance or q.iloc[0]["instance_id"]

    if args.details:
        print("\nDATASET DETAILS:")
        try:
            from datasets import load_dataset
            ds = load_dataset(args.dataset_name, split=args.split)
            row = next(r for r in ds if r["instance_id"] == iid)
            for k in ["instance_id", "repo", "base_commit", "problem_statement", "FAIL_TO_PASS", "PASS_TO_PASS"]:
                print("\n" + "=" * 80)
                print(k)
                print("=" * 80)
                v = row.get(k)
                if isinstance(v, (list, dict)):
                    print(json.dumps(v, indent=2, ensure_ascii=False))
                else:
                    print(v)
        except Exception as e:
            print("Dataset details could not be loaded:", repr(e))


def cmd_image(args):
    regex = args.regex or image_regex(args.instance)
    name = args.name or container_name(args.instance)

    out = subprocess.check_output(
        "docker images --format '{{.Repository}}:{{.Tag}}'",
        shell=True,
        text=True,
    )
    matches = [x for x in out.splitlines() if re.search(regex, x)]

    print("REGEX:", regex)
    print("MATCHES:")
    for item in matches:
        print(item)

    if not matches:
        candidates = image_candidates(args.instance)
        print("No local matching image found.")
        print("CANDIDATES:")
        for item in candidates:
            print(item)

        if args.pull or args.start:
            if not candidates:
                raise SystemExit("No candidate image name could be inferred.")
            image = candidates[0]
            print("PULLING:", image)
            sh(f"docker pull {image}", check=True)
            matches = [image]
        else:
            raise SystemExit("No matching image found. Re-run with --pull or --start.")

    image = matches[0]
    print("IMAGE:", image)
    print("CONTAINER:", name)

    if args.start:
        sh(f"docker rm -f {name} 2>/dev/null || true", check=False)
        sh(f"docker run -d --name {name} -w / --rm {image} sleep {args.sleep}")
        sh(f"docker exec {name} bash -lc 'cd /testbed && git status --short && find . -maxdepth 2 -type f | head -80'", check=False)


def write_prediction(instance, patch_path, tag, batch, allow_tests=False):
    patch_path = Path(patch_path)
    patch = patch_path.read_text(encoding="utf-8", errors="replace")

    assert patch.strip(), "Patch empty"
    if not allow_tests:
        assert "tests/" not in patch and "/tests/" not in patch, "Patch contains tests/"

    pred_dir = ROOT / f"e3_50_runs/{batch}/manual_predictions"
    pred_dir.mkdir(parents=True, exist_ok=True)

    pred_path = pred_dir / f"{instance}.{tag}.predictions.jsonl"
    model_name = f"e3_manual_repaired_{tag}"
    run_id = f"e3_{batch}_{tag}"

    row = {
        "instance_id": instance,
        "model_name_or_path": model_name,
        "model_patch": patch,
    }

    pred_path.write_text(json.dumps(row, ensure_ascii=False) + "\n", encoding="utf-8")

    print("PATCH:", patch_path)
    print("PREDICTION:", pred_path)
    print("MODEL:", model_name)
    print("RUN_ID:", run_id)
    print("PATCH_LINES:", len(patch.splitlines()))

    return pred_path, model_name, run_id


def cmd_patch2pred(args):
    write_prediction(args.instance, args.patch, args.tag, args.batch, args.allow_tests)


def cmd_eval(args):
    pred_path, model_name, run_id = write_prediction(
        args.instance,
        args.patch,
        args.tag,
        args.batch,
        args.allow_tests,
    )

    report_dir = ROOT / f"e3_50_reports/{args.batch}/{args.instance}"
    report_dir.mkdir(parents=True, exist_ok=True)

    cmd = (
        "python -m swebench.harness.run_evaluation "
        f"--dataset_name {args.dataset_name} "
        f"--split {args.split} "
        f"--instance_ids {args.instance} "
        f"--predictions_path {pred_path} "
        f"--max_workers {args.max_workers} "
        f"--run_id {run_id} "
        f"--report_dir {report_dir}"
    )
    sh(cmd)

    root_report = Path(f"{model_name}.{run_id}.json")
    if root_report.exists():
        print("\nROOT SUMMARY:")
        print(root_report.read_text(encoding="utf-8"))

    detail = Path("logs/run_evaluation") / run_id / model_name / args.instance / "report.json"
    if detail.exists():
        print("\nREPORT JSON:")
        print(detail.read_text(encoding="utf-8"))


def print_failure_block(test_output):
    p = Path(test_output)
    if not p.exists():
        print("test_output not found:", p)
        return

    text = p.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()

    for i, line in enumerate(lines):
        if "FAILURES" in line or "ERRORS" in line:
            start = max(0, i - 30)
            end = min(len(lines), i + 700)
            print("\n".join(f"{n+1}: {lines[n]}" for n in range(start, end)))
            return

    print("FAILURES/ERRORS başlığı bulunamadı. Son 250 satır:")
    tail = lines[-250:]
    offset = max(0, len(lines) - 250)
    print("\n".join(f"{offset+n+1}: {line}" for n, line in enumerate(tail)))


def cmd_failure(args):
    model_name = args.model or f"e3_manual_repaired_{args.tag}"
    run_id = args.run_id or f"e3_{args.batch}_{args.tag}"

    base = Path("logs/run_evaluation") / run_id / model_name / args.instance

    root_report = Path(f"{model_name}.{run_id}.json")
    report_json = base / "report.json"
    patch_diff = base / "patch.diff"
    test_output = base / "test_output.txt"

    print("ROOT REPORT:", root_report)
    if root_report.exists():
        print(root_report.read_text(encoding="utf-8"))

    print("\nREPORT JSON:", report_json)
    if report_json.exists():
        print(report_json.read_text(encoding="utf-8"))

    print("\nPATCH DIFF:", patch_diff)
    if patch_diff.exists():
        print(patch_diff.read_text(encoding="utf-8", errors="replace"))

    print("\nFAILURE BODY:")
    print_failure_block(test_output)

    print("\nGREP:")
    if test_output.exists():
        grep = (
            "grep -n \"FAILED\\|ERROR\\|FAILURES\\|Traceback\\|AssertionError\\|ValueError\\|TypeError\\|IndentationError\\|"
            "ACTUAL\\|DESIRED\\|assert\" "
            f"{test_output} | head -320"
        )
        sh(grep, check=False)


def cmd_mark(args):
    df = load_tracker()

    mask = df["instance_id"] == args.instance
    if not mask.any():
        raise SystemExit(f"Tracker row not found: {args.instance}")

    model_name = args.model or f"e3_manual_repaired_{args.tag}"
    run_id = args.run_id or f"e3_{args.batch}_{args.tag}"
    report = Path(args.report) if args.report else Path(f"{model_name}.{run_id}.json")

    if not report.exists():
        raise SystemExit(f"Report not found: {report}")

    data = json.loads(report.read_text(encoding="utf-8"))
    resolved = int(data.get("resolved_instances", 0))

    if resolved != 1 and not args.force:
        raise SystemExit(f"Report is not resolved. Use --force to mark anyway: {report}")

    report_dir = ROOT / f"e3_50_reports/{args.batch}/{args.instance}"
    report_dir.mkdir(parents=True, exist_ok=True)

    target = report_dir / report.name
    target.write_text(report.read_text(encoding="utf-8"), encoding="utf-8")

    df.loc[mask, "resolved"] = "true"
    df.loc[mask, "repair_needed"] = "no"
    df.loc[mask, "repair_attempts"] = str(args.attempts)
    df.loc[mask, "rs_v2_ready"] = "yes"
    df.loc[mask, "eval_report_path"] = str(target)

    note_add = " | " + args.note
    old_notes = df.loc[mask, "notes"].astype(str)
    df.loc[mask, "notes"] = old_notes.where(
        old_notes.str.contains(args.note, regex=False),
        old_notes + note_add,
    )

    df.to_csv(TRACKER, index=False, encoding="utf-8")

    print("✅ MARKED RESOLVED:", args.instance)
    print("REPORT_COPIED:", target)

    b = df[df["batch"] == args.batch].copy()
    summary = {
        "batch": args.batch,
        "total_instances": int(len(b)),
        "resolved_true": int((b["resolved"] == "true").sum()),
        "resolved_false": int((b["resolved"] != "true").sum()),
        "remaining_targeted_repair": int(((b["resolved"] != "true") & (b["repair_needed"] == "targeted_repair_required")).sum()),
    }
    print(json.dumps(summary, indent=2, ensure_ascii=False))


def cmd_finalize(args):
    df = load_tracker()
    b = df[df["batch"] == args.batch].copy()

    out_table_dir = ROOT / "e3_50_tables"
    out_report_dir = ROOT / f"e3_50_reports/{args.batch}/final_report"
    out_report_dir.mkdir(parents=True, exist_ok=True)

    summary = {
        "batch": args.batch,
        "total_instances": int(len(b)),
        "resolved_true": int((b["resolved"] == "true").sum()),
        "resolved_false": int((b["resolved"] != "true").sum()),
        "manual_repaired_count": int(((b["resolved"] == "true") & (b["repair_attempts"] != "")).sum()),
        "remaining_targeted_repair": int(((b["resolved"] != "true") & (b["repair_needed"] == "targeted_repair_required")).sum()),
        "batch_status": "complete" if int((b["resolved"] == "true").sum()) == int(len(b)) else "incomplete",
    }

    summary_path = out_report_dir / f"{args.batch}_final_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

    cols = [
        "instance_id",
        "repo",
        "general_outcome",
        "primary_failure_type",
        "resolved",
        "repair_needed",
        "repair_attempts",
        "rs_v2_ready",
        "eval_report_path",
        "notes",
    ]
    cols = [c for c in cols if c in b.columns]

    final_table = b[cols].copy()

    csv_path = out_table_dir / f"{args.batch}_final_status_table.csv"
    final_table.to_csv(csv_path, index=False, encoding="utf-8")

    md_path = out_table_dir / f"{args.batch}_final_status_table.md"

    def md_escape(x):
        return str(x).replace("|", "\\|").replace("\n", " ")

    headers = list(final_table.columns)
    rows = final_table.astype(str).values.tolist()

    md_lines = []
    md_lines.append("| " + " | ".join(headers) + " |")
    md_lines.append("| " + " | ".join(["---"] * len(headers)) + " |")
    for row in rows:
        md_lines.append("| " + " | ".join(md_escape(v) for v in row) + " |")
    md_path.write_text("\n".join(md_lines), encoding="utf-8")

    remaining = b[
        (b["resolved"] != "true")
        & (b["repair_needed"] == "targeted_repair_required")
    ].copy()

    remaining_path = out_table_dir / f"{args.batch}_remaining_targeted_repair_queue_final.csv"
    remaining[cols].to_csv(remaining_path, index=False, encoding="utf-8")

    manual = b[(b["repair_attempts"] != "")].copy()
    manual_cols = [c for c in ["instance_id", "repo", "resolved", "repair_attempts", "eval_report_path", "notes"] if c in b.columns]
    manual_path = out_table_dir / f"{args.batch}_manual_repair_summary.csv"
    manual[manual_cols].to_csv(manual_path, index=False, encoding="utf-8")

    report_path = out_report_dir / f"{args.batch}_final_report.md"

    resolved_instances = b[b["resolved"] == "true"]["instance_id"].tolist()
    unresolved_instances = b[b["resolved"] != "true"]["instance_id"].tolist()
    manual_instances = manual["instance_id"].tolist()

    report = f"""# E3 SWE-bench Expanded - {args.batch} Final Report

## Genel Durum

- Batch: {args.batch}
- Toplam instance: {summary["total_instances"]}
- Çözülen instance sayısı: {summary["resolved_true"]}
- Çözülmeyen instance sayısı: {summary["resolved_false"]}
- Manuel repair yapılan instance sayısı: {summary["manual_repaired_count"]}
- Kalan targeted repair sayısı: {summary["remaining_targeted_repair"]}
- Batch durumu: {summary["batch_status"]}

## Çözülen Instance Listesi

{chr(10).join("- " + x for x in resolved_instances)}

## Manuel Repair Yapılan Instance Listesi

{chr(10).join("- " + x for x in manual_instances)}

## Çözülmeyen Instance Listesi

{chr(10).join("- " + x for x in unresolved_instances) if unresolved_instances else "- Yok"}

## Önemli Çıktı Dosyaları

- Final summary JSON: `{summary_path}`
- Final status CSV: `{csv_path}`
- Final status Markdown: `{md_path}`
- Manual repair summary CSV: `{manual_path}`
- Remaining repair queue CSV: `{remaining_path}`

## Sonuç

{args.batch} için targeted repair kuyruğu tamamlandıysa batch kapanmış kabul edilir.
"""

    report_path.write_text(report, encoding="utf-8")

    print("FINAL_SUMMARY:")
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    print("\nOUTPUT_FILES:")
    print("SUMMARY_JSON:", summary_path)
    print("FINAL_STATUS_CSV:", csv_path)
    print("FINAL_STATUS_MD:", md_path)
    print("MANUAL_REPAIR_CSV:", manual_path)
    print("REMAINING_QUEUE_CSV:", remaining_path)
    print("FINAL_REPORT_MD:", report_path)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("status")
    p.add_argument("--batch", required=True)
    p.set_defaults(func=cmd_status)

    p = sub.add_parser("next")
    p.add_argument("--batch", required=True)
    p.add_argument("--limit", type=int, default=5)
    p.add_argument("--details", action="store_true")
    p.add_argument("--instance")
    p.add_argument("--dataset-name", default="princeton-nlp/SWE-bench_Lite")
    p.add_argument("--split", default="test")
    p.set_defaults(func=cmd_next)

    p = sub.add_parser("image")
    p.add_argument("--instance", required=True)
    p.add_argument("--regex")
    p.add_argument("--name")
    p.add_argument("--start", action="store_true")
    p.add_argument("--pull", action="store_true")
    p.add_argument("--sleep", default="3h")
    p.set_defaults(func=cmd_image)

    p = sub.add_parser("patch2pred")
    p.add_argument("--batch", required=True)
    p.add_argument("--instance", required=True)
    p.add_argument("--patch", required=True)
    p.add_argument("--tag", required=True)
    p.add_argument("--allow-tests", action="store_true")
    p.set_defaults(func=cmd_patch2pred)

    p = sub.add_parser("eval")
    p.add_argument("--batch", required=True)
    p.add_argument("--instance", required=True)
    p.add_argument("--patch", required=True)
    p.add_argument("--tag", required=True)
    p.add_argument("--dataset-name", default="princeton-nlp/SWE-bench_Lite")
    p.add_argument("--split", default="test")
    p.add_argument("--max-workers", default="1")
    p.add_argument("--allow-tests", action="store_true")
    p.set_defaults(func=cmd_eval)

    p = sub.add_parser("failure")
    p.add_argument("--batch", required=True)
    p.add_argument("--instance", required=True)
    p.add_argument("--tag", required=True)
    p.add_argument("--model")
    p.add_argument("--run-id")
    p.set_defaults(func=cmd_failure)

    p = sub.add_parser("mark")
    p.add_argument("--batch", required=True)
    p.add_argument("--instance", required=True)
    p.add_argument("--tag", required=True)
    p.add_argument("--attempts", required=True)
    p.add_argument("--note", required=True)
    p.add_argument("--report")
    p.add_argument("--model")
    p.add_argument("--run-id")
    p.add_argument("--force", action="store_true")
    p.set_defaults(func=cmd_mark)

    p = sub.add_parser("finalize")
    p.add_argument("--batch", required=True)
    p.set_defaults(func=cmd_finalize)

    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
