# -*- coding: utf-8 -*-
import pandas as pd
from pathlib import Path

PLAN = Path("outputs/12_swebench_expanded/e3_50_plan")
RUNS = Path("outputs/12_swebench_expanded/e3_50_runs")
TABLES = Path("outputs/12_swebench_expanded/e3_50_tables")

RUNS.mkdir(parents=True, exist_ok=True)
TABLES.mkdir(parents=True, exist_ok=True)

src = PLAN / "e3_next30_selected_instances_balanced.csv"
assert src.exists(), f"Missing manifest: {src}"

df = pd.read_csv(src)

# Sıralamayı manifestteki sırayla koruyoruz.
df = df.reset_index(drop=True)

batch_names = []
for i in range(len(df)):
    batch_no = i // 10 + 1
    batch_names.append(f"batch_{batch_no:02d}")

df["batch"] = batch_names
df["e3_general_status"] = "pending"
df["general_model"] = "qwen3:8b"
df["general_outcome"] = ""
df["primary_failure_type"] = ""
df["failure_tags"] = ""
df["traj_path"] = ""
df["prediction_path"] = ""
df["patch_path"] = ""
df["eval_report_path"] = ""
df["resolved"] = ""
df["repair_needed"] = ""
df["repair_attempts"] = ""
df["rs_v2_ready"] = ""
df["notes"] = ""

# Ana tracker
tracker_path = TABLES / "e3_next30_status_tracker.csv"
df.to_csv(tracker_path, index=False, encoding="utf-8")

# Batch klasörleri ve txt/csv dosyaları
for batch, g in df.groupby("batch", sort=True):
    bdir = RUNS / batch
    bdir.mkdir(parents=True, exist_ok=True)

    ids = g["instance_id"].tolist()

    (bdir / f"{batch}_instance_ids.txt").write_text(
        "\n".join(ids) + "\n",
        encoding="utf-8"
    )

    g.to_csv(bdir / f"{batch}_manifest.csv", index=False, encoding="utf-8")

# Özet
summary_lines = []
summary_lines.append("# E3 Balanced Next30 Batch Plan\n")
summary_lines.append(f"- Total new instances: {len(df)}")
summary_lines.append(f"- Batch count: {df['batch'].nunique()}")
summary_lines.append("\n## Batch sizes\n")
summary_lines.append(df["batch"].value_counts().sort_index().to_string())
summary_lines.append("\n\n## Repository distribution by batch\n")
summary_lines.append(pd.crosstab(df["batch"], df["repo"]).to_string())
summary_lines.append("\n\n## Batch instance IDs\n")

for batch, g in df.groupby("batch", sort=True):
    summary_lines.append(f"\n### {batch}\n")
    for iid in g["instance_id"]:
        summary_lines.append(f"- {iid}")

summary_path = PLAN / "e3_batch_plan_summary.md"
summary_path.write_text("\n".join(summary_lines), encoding="utf-8")

print("CREATED:")
print(tracker_path)
print(summary_path)

print("\nBATCH FILES:")
for p in sorted(RUNS.glob("batch_*/*")):
    print("-", p)

print("\nBATCH SIZES:")
print(df["batch"].value_counts().sort_index())

print("\nREPO DISTRIBUTION BY BATCH:")
print(pd.crosstab(df["batch"], df["repo"]))
