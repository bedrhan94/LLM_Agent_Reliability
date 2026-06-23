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

# İlk 30 instance seçiliyor. Gerekirse sonra repo dağılımına göre düzenleriz.
next30 = remaining.head(30).copy()
next30["e3_status"] = "selected_for_expansion"
next30["target_phase"] = "E3_SWEbench_50"

full50 = pd.concat([
    df[df["already_completed"] == True].assign(e3_status="completed_pilot_20", target_phase="pilot"),
    next30
], ignore_index=True)

df.to_csv(OUT / "swebench_lite_test_all_instances.csv", index=False, encoding="utf-8")
next30.to_csv(OUT / "e3_next30_selected_instances.csv", index=False, encoding="utf-8")
full50.to_csv(OUT / "e3_target50_manifest.csv", index=False, encoding="utf-8")

(OUT / "e3_next30_instance_ids.txt").write_text(
    "\n".join(next30["instance_id"].tolist()) + "\n",
    encoding="utf-8"
)

summary = []
summary.append("# E3 SWE-bench 50 Expansion Manifest\n")
summary.append(f"- Completed pilot instances: {len(completed_20)}")
summary.append(f"- Newly selected instances: {len(next30)}")
summary.append(f"- Target total: {len(completed_20) + len(next30)}\n")
summary.append("## New 30 repository distribution\n")
summary.append(next30["repo"].value_counts().to_string())
summary.append("\n\n## New 30 instance IDs\n")
for iid in next30["instance_id"]:
    summary.append(f"- {iid}")

(OUT / "e3_manifest_summary.md").write_text("\n".join(summary), encoding="utf-8")

print("CREATED:")
print(OUT / "e3_next30_selected_instances.csv")
print(OUT / "e3_target50_manifest.csv")
print(OUT / "e3_next30_instance_ids.txt")
print(OUT / "e3_manifest_summary.md")

print("\nNEXT 30:")
for iid in next30["instance_id"]:
    print(iid)

print("\nREPO DISTRIBUTION:")
print(next30["repo"].value_counts())
