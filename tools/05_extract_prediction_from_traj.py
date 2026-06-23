import argparse
import json
import re
from pathlib import Path


def walk_strings(obj):
    if isinstance(obj, dict):
        for value in obj.values():
            yield from walk_strings(value)
    elif isinstance(obj, list):
        for value in obj:
            yield from walk_strings(value)
    elif isinstance(obj, str):
        yield obj


def extract_diff(text):
    if "diff --git" not in text:
        return None

    start = text.find("diff --git")
    diff = text[start:]

    # Tool output format may contain closing XML-like marker.
    end_marker = "</output>"
    if end_marker in diff:
        diff = diff.split(end_marker, 1)[0]

    # If another separator accidentally appears, keep only the diff area.
    diff = diff.strip() + "\n"
    return diff


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--traj", required=True)
    parser.add_argument("--instance_id", required=True)
    parser.add_argument("--model", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    traj_path = Path(args.traj)
    out_path = Path(args.out)

    data = json.loads(traj_path.read_text(encoding="utf-8"))

    diffs = []
    for s in walk_strings(data):
        diff = extract_diff(s)
        if diff:
            diffs.append(diff)

    if not diffs:
        raise RuntimeError("Trajectory içinde 'diff --git' bulunamadı.")

    # Genelde son diff en güncel patch olur.
    patch = diffs[-1]

    row = {
        "instance_id": args.instance_id,
        "model_name_or_path": args.model,
        "model_patch": patch,
    }

    out_path.parent.mkdir(parents=True, exist_ok=True)

    with out_path.open("w", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")

    print(f"Saved: {out_path}")
    print("\nExtracted patch:\n")
    print(patch)


if __name__ == "__main__":
    main()
