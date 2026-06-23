# -*- coding: utf-8 -*-
import pandas as pd
from pathlib import Path
from datasets import load_dataset

OUT = Path("outputs/12_swebench_expanded/e3_50_plan")
OUT.mkdir(parents=True, exist_ok=True)

completed_20 = {
    "django__django-13551",
    "django__django-11099",
    "matplotlib__matplotlib-25498",
    "matplotlib__matplotlib-23476",
    "pallets__flask-4045",
    "astropy__astropy-12907",
    "astropy__astropy-14182",
    "astropy__astropy-14365",
    "astropy__astropy-14995",
    "mwaskom__seaborn-2848",
    "mwaskom__seaborn-3010",
    "mwaskom__seaborn-3190",
    "mwaskom__seaborn-3407",
    "psf__requests-1963",
    "psf__requests-2148",
    "pallets__flask-4992",
    "pallets__flask-5063",
    "astropy__astropy-6938",
    "astropy__astropy-7746",
    "psf__requests-2317",
}

ds = load_dataset("princeton-nlp/SWE-bench_Lite", split="test")

rows = []
for item in ds:
    iid = item["instance_id"]
    repo = iid.split("__")[0]
    rows.append({
        "instance_id": iid,
        "repo": repo,
        "already_completed": iid in completed_20,
        "problem_statement": item.get("problem_statement", "")[:500].replace("\n", " "),
    })

df = pd.DataFrame(rows)
remaining = df[df["already_completed"] == False].copy()

# Önce eski naive çıktıyı sakla.
old_next30 = OUT / "e3_next30_selected_instances.csv"
if old_next30.exists():
    old = pd.read_csv(old_next30)
    old.to_csv(OUT / "e3_next30_naive_first30_django_only.csv", index=False, encoding="utf-8")

# Repo bazlı round-robin seçim.
groups = {
    repo: g.sort_values("instance_id").reset_index(drop=True)
    for repo, g in remaining.groupby("repo")
}

# Büyük repolar önce değil, repo adını sabitleyerek deterministik gidelim.
repos = sorted(groups.keys())

selected_rows = []
cursor = {repo: 0 for repo in repos}

while len(selected_rows) < 30:
    progressed = False
    for repo in repos:
        g = groups[repo]
        idx = cursor[repo]
        if idx < len(g):
            selected_rows.append(g.iloc[idx].to_dict())
            cursor[repo] += 1
            progressed = True
            if len(selected_rows) >= 30:
                break
    if not progressed:
        break

balanced30 = pd.DataFrame(selected_rows)
balanced30["e3_status"] = "selected_for_expansion_balanced"
balanced30["target_phase"] = "E3_SWEbench_50"

full50 = pd.concat([
    df[df["already_completed"] == True].assign(
        e3_status="completed_pilot_20",
        target_phase="pilot"
    ),
    balanced30
], ignore_index=True)

df.to_csv(OUT / "swebench_lite_test_all_instances.csv", index=False, encoding="utf-8")
balanced30.to_csv(OUT / "e3_next30_selected_instances_balanced.csv", index=False, encoding="utf-8")
balanced30.to_csv(OUT / "e3_next30_selected_instances.csv", index=False, encoding="utf-8")
full50.to_csv(OUT / "e3_target50_manifest_balanced.csv", index=False, encoding="utf-8")
full50.to_csv(OUT / "e3_target50_manifest.csv", index=False, encoding="utf-8")

(OUT / "e3_next30_instance_ids_balanced.txt").write_text(
    "\n".join(balanced30["instance_id"].tolist()) + "\n",
    encoding="utf-8"
)

(OUT / "e3_next30_instance_ids.txt").write_text(
    "\n".join(balanced30["instance_id"].tolist()) + "\n",
    encoding="utf-8"
)

summary = []
summary.append("# E3 SWE-bench 50 Balanced Expansion Manifest\n")
summary.append(f"- Completed pilot instances: {len(completed_20)}")
summary.append(f"- Newly selected balanced instances: {len(balanced30)}")
summary.append(f"- Target total: {len(completed_20) + len(balanced30)}\n")

summary.append("## New 30 repository distribution\n")
summary.append(balanced30["repo"].value_counts().to_string())

summary.append("\n\n## Target 50 repository distribution\n")
summary.append(full50["repo"].value_counts().to_string())

summary.append("\n\n## New balanced 30 instance IDs\n")
for iid in balanced30["instance_id"]:
    summary.append(f"- {iid}")

(OUT / "e3_manifest_summary_balanced.md").write_text("\n".join(summary), encoding="utf-8")
(OUT / "e3_manifest_summary.md").write_text("\n".join(summary), encoding="utf-8")

print("CREATED BALANCED MANIFEST:")
print(OUT / "e3_next30_selected_instances_balanced.csv")
print(OUT / "e3_target50_manifest_balanced.csv")
print(OUT / "e3_next30_instance_ids_balanced.txt")
print(OUT / "e3_manifest_summary_balanced.md")

print("\nNEXT BALANCED 30:")
for iid in balanced30["instance_id"]:
    print(iid)

print("\nNEW 30 REPO DISTRIBUTION:")
print(balanced30["repo"].value_counts())

print("\nTARGET 50 REPO DISTRIBUTION:")
print(full50["repo"].value_counts())
