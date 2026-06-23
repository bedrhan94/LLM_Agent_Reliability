import argparse
import json
import random
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed" / "swebench_lite.jsonl"
OUT = ROOT / "data" / "manifests"

OUT.mkdir(parents=True, exist_ok=True)

def load_jsonl(path):
    rows = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            rows.append(json.loads(line))
    return rows

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["pilot", "main"], default="pilot")
    parser.add_argument("--sample_size", type=int, default=10)
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    if not DATA.exists():
        raise FileNotFoundError(
            f"{DATA} bulunamadı. Önce tools/01_download_datasets.py çalıştır."
        )

    rows = load_jsonl(DATA)
    random.seed(args.seed)

    sample = random.sample(rows, min(args.sample_size, len(rows)))

    manifest = []
    for item in sample:
        for repeat_id in range(1, args.repeats + 1):
            manifest.append({
                "run_id": f"{args.mode}_{item['instance_id']}_r{repeat_id}",
                "instance_id": item["instance_id"],
                "repo": item.get("repo"),
                "base_commit": item.get("base_commit"),
                "dataset": "SWE-bench_Lite",
                "split": "test",
                "repeat_id": repeat_id,
                "status": "pending",
            })

    df = pd.DataFrame(manifest)
    out_path = OUT / f"{args.mode}_manifest.csv"
    df.to_csv(out_path, index=False)

    print(f"Saved: {out_path}")
    print(f"Rows: {len(df)}")
    print(df.head())

if __name__ == "__main__":
    main()
