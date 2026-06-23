import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "08_tables" / "all_eval_reports_summary.csv"

rows = []

for p in ROOT.rglob("*.json"):
    name = p.name

    # SWE-bench report dosyalarını hedefliyoruz.
    if ".raps_" not in name and not name.startswith("gold."):
        continue

    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        continue

    if "total_instances" not in data:
        continue

    rows.append({
        "report_path": str(p.relative_to(ROOT)),
        "report_name": name,
        "total_instances": data.get("total_instances"),
        "submitted_instances": data.get("submitted_instances"),
        "completed_instances": data.get("completed_instances"),
        "resolved_instances": data.get("resolved_instances"),
        "unresolved_instances": data.get("unresolved_instances"),
        "empty_patch_instances": data.get("empty_patch_instances"),
        "error_instances": data.get("error_instances"),
        "resolved_ids": ",".join(data.get("resolved_ids", [])),
        "unresolved_ids": ",".join(data.get("unresolved_ids", [])),
        "error_ids": ",".join(data.get("error_ids", [])),
    })

df = pd.DataFrame(rows)

if not df.empty:
    df = df.sort_values(["report_name", "report_path"])

OUT.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(OUT, index=False)

print(f"Saved: {OUT}")
print(df.to_string(index=False))
