import json
from pathlib import Path
from datasets import load_dataset

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "01_dataset"
DATA = ROOT / "data" / "processed"

OUT.mkdir(parents=True, exist_ok=True)
DATA.mkdir(parents=True, exist_ok=True)

DATASETS = {
    "swebench_lite": ("SWE-bench/SWE-bench_Lite", "test"),
    "swebench_verified": ("SWE-bench/SWE-bench_Verified", "test"),
}

def save_jsonl(dataset, path):
    with open(path, "w", encoding="utf-8") as f:
        for row in dataset:
            f.write(json.dumps(dict(row), ensure_ascii=False) + "\n")

summary = {}

for key, (hf_name, split) in DATASETS.items():
    print(f"Downloading {hf_name} / {split}")
    ds = load_dataset(hf_name, split=split)
    out_path = DATA / f"{key}.jsonl"
    save_jsonl(ds, out_path)

    summary[key] = {
        "hf_name": hf_name,
        "split": split,
        "num_instances": len(ds),
        "columns": list(ds.column_names),
        "first_instance_id": ds[0].get("instance_id"),
        "saved_to": str(out_path),
    }

summary_path = OUT / "dataset_summary.json"
summary_path.write_text(
    json.dumps(summary, indent=2, ensure_ascii=False),
    encoding="utf-8"
)

print(json.dumps(summary, indent=2, ensure_ascii=False))
print(f"\nSaved summary to: {summary_path}")
