from pathlib import Path
import csv
import hashlib
from datetime import datetime

ROOT = Path.cwd()
OUT = ROOT / "outputs"
RUN = OUT / "23_budgeted_a2_rerun_pilot"
RUN.mkdir(parents=True, exist_ok=True)

A2_CLEAN = OUT / "18_q1_costed_hitl" / "a2_costed_iteration_log_MERGED_50_VERIFIED_CLEAN_PATCH_PROVENANCE.csv"
PROXY = OUT / "22_q1_strengthening" / "a2_retrospective_budget_artifact_proxy_PRECISE.csv"

targets_csv = RUN / "budgeted_a2_pilot10_targets.csv"
attempt_log = RUN / "budgeted_a2_attempt_log.csv"
summary_csv = RUN / "budgeted_a2_summary.csv"
protocol_md = RUN / "BUDGETED_A2_RERUN_PROTOCOL.md"
notes_md = RUN / "operator_notes.md"

def read_csv(path):
    with path.open("r", encoding="utf-8", errors="replace", newline="") as f:
        return list(csv.DictReader(f))

a2_rows = read_csv(A2_CLEAN)
proxy_rows = read_csv(PROXY)

if not a2_rows:
    raise FileNotFoundError(A2_CLEAN)
if not proxy_rows:
    raise FileNotFoundError(PROXY)

def pick_col(headers, names):
    lower = {h.lower(): h for h in headers}
    for n in names:
        if n.lower() in lower:
            return lower[n.lower()]
    for h in headers:
        for n in names:
            if n.lower() in h.lower():
                return h
    return None

a2_headers = list(a2_rows[0].keys())
instance_col = pick_col(a2_headers, ["instance_id", "swebench_instance_id", "task_id", "instance", "id"])
repo_col = pick_col(a2_headers, ["repo", "repository", "repo_name"])
prov_col = pick_col(a2_headers, ["a2_provenance", "provenance", "provenance_block", "source_block"])
patch_status_col = pick_col(a2_headers, ["patch_provenance_status", "patch_status", "a2_patch_provenance_status"])

if not instance_col:
    raise RuntimeError(f"Could not infer instance column from {a2_headers}")

proxy_by_id = {r["instance_id"]: r for r in proxy_rows if "instance_id" in r}

merged = []
for r in a2_rows:
    iid = str(r.get(instance_col, "")).strip()
    pr = proxy_by_id.get(iid, {})
    merged.append({
        "instance_id": iid,
        "repository": r.get(repo_col, "") if repo_col else "",
        "provenance_block": r.get(prov_col, "") if prov_col else "",
        "patch_provenance_status": r.get(patch_status_col, "") if patch_status_col else "",
        "proxy_patch_or_diff_count": pr.get("patch_or_diff_file_count", ""),
        "proxy_eval_or_status_count": pr.get("eval_or_status_file_count", ""),
        "proxy_trajectory_count": pr.get("trajectory_file_count", ""),
        "proxy_prediction_count": pr.get("prediction_file_count", ""),
        "selection_note": "",
    })

def stable_score(s):
    return int(hashlib.sha256(s.encode("utf-8")).hexdigest()[:12], 16)

# Deterministic balanced pilot:
# Prefer 5 pilot20 + 5 expanded30 if available.
pilot = [x for x in merged if "pilot" in x["provenance_block"].lower()]
expanded = [x for x in merged if "expanded" in x["provenance_block"].lower() or "e3" in x["provenance_block"].lower()]

pilot = sorted(pilot, key=lambda x: stable_score(x["instance_id"]))
expanded = sorted(expanded, key=lambda x: stable_score(x["instance_id"]))

selected = []
selected.extend(pilot[:5])
selected.extend(expanded[:5])

# Fallback if provenance text differs
if len(selected) < 10:
    already = {x["instance_id"] for x in selected}
    rest = [x for x in sorted(merged, key=lambda x: stable_score(x["instance_id"])) if x["instance_id"] not in already]
    selected.extend(rest[:10-len(selected)])

selected = selected[:10]

for i, x in enumerate(selected, start=1):
    x["pilot_order"] = i
    if "pilot" in x["provenance_block"].lower():
        x["selection_note"] = "pilot20 provenance block selected for budgeted rerun pilot"
    elif "expanded" in x["provenance_block"].lower() or "e3" in x["provenance_block"].lower():
        x["selection_note"] = "expanded30/E3 provenance block selected for budgeted rerun pilot"
    else:
        x["selection_note"] = "selected by deterministic fallback"

target_fields = [
    "pilot_order",
    "instance_id",
    "repository",
    "provenance_block",
    "patch_provenance_status",
    "proxy_patch_or_diff_count",
    "proxy_eval_or_status_count",
    "proxy_trajectory_count",
    "proxy_prediction_count",
    "selection_note",
]

with targets_csv.open("w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=target_fields)
    w.writeheader()
    w.writerows(selected)

attempt_fields = [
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

if not attempt_log.exists():
    with attempt_log.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=attempt_fields)
        w.writeheader()

if not summary_csv.exists():
    with summary_csv.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=[
            "instance_id",
            "total_attempts_logged",
            "total_human_minutes_logged",
            "resolved",
            "first_resolved_attempt",
            "intervention_types_used",
            "patch_author_sources_used",
            "note",
        ])
        w.writeheader()

protocol_md.write_text(f"""# Budgeted A2 Rerun Pilot Protocol

Generated: {datetime.now().isoformat(timespec="seconds")}

## Purpose

This pilot creates real prospective logs for a 10-instance A2 rerun. The goal is to answer the reviewer-critical question:

> How much intervention budget is needed for guided HITL repair?

## Pilot target file

`{targets_csv}`

## Attempt log file

`{attempt_log}`

## Rules

1. Do not edit the attempt log manually unless correcting a typo.
2. Log every attempt, including failed attempts.
3. Log human time honestly.
4. Do not invent token/cost values.
5. If token usage is unavailable for local model runs, leave it out.
6. Each attempt must have:
   - intervention_type
   - patch_author_source
   - local_test_result
   - swebench_resolved if evaluation was run
7. Stop conditions for each instance:
   - resolved by SWE-bench evaluation, or
   - max_attempts reached, or
   - manual stop with reason.

## Recommended budget

For the pilot:
- max_attempts_per_instance: 5
- max_human_minutes_per_instance: 30

This is a pilot measurement, not a full replacement for the existing retrospective A2 evidence.

## Intervention type vocabulary

Use one of:
- failure_inspection
- localization_guidance
- prompt_refinement
- targeted_patch_construction
- validation_and_submission
- other

## Patch author source vocabulary

Use one of:
- model_only
- human_only
- mixed_model_human
- no_patch
- unknown

## Human role vocabulary

Use one of:
- failure_analyst
- prompt_designer
- patch_editor
- validator
- mixed
""", encoding="utf-8")

notes_md.write_text("""# Operator Notes

Use this file for free-form notes while running the budgeted A2 pilot.

Do not use this file as the primary structured log. The structured attempt log is:

`budgeted_a2_attempt_log.csv`
""", encoding="utf-8")

for x in selected:
    d = RUN / "instances" / f"{int(x['pilot_order']):02d}_{x['instance_id']}"
    d.mkdir(parents=True, exist_ok=True)
    (d / "README.md").write_text(f"""# Budgeted A2 Pilot Instance

pilot_order: {x['pilot_order']}
instance_id: {x['instance_id']}
repository: {x['repository']}
provenance_block: {x['provenance_block']}

Use this directory to store patches, notes, test output, and screenshots/logs for this rerun instance.
""", encoding="utf-8")

print("DONE")
print("Pilot targets:", targets_csv)
print("Attempt log:", attempt_log)
print("Protocol:", protocol_md)
print("Run dir:", RUN)
