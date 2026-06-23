# -*- coding: utf-8 -*-
"""
Run MBPP mini baseline with Ollama models.

Outputs:
- outputs/11_mbpp/<model>_mbpp_<N>_generations.csv
- outputs/11_mbpp/<model>_mbpp_<N>_detailed_results.csv
- outputs/11_mbpp/<model>_mbpp_<N>_summary.csv
- outputs/11_mbpp/<model>_mbpp_<N>_failed_tasks.csv
"""

import argparse
import json
import re
import subprocess
import tempfile
import time
from pathlib import Path

import pandas as pd
import requests
from datasets import load_dataset
from tqdm import tqdm


def call_ollama_chat(prompt, model, host, temperature, num_predict):
    url = host.rstrip("/") + "/api/chat"
    payload = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": "You are a Python coding assistant. Return only executable Python code. No markdown. No explanation.",
            },
            {
                "role": "user",
                "content": prompt,
            },
        ],
        "stream": False,
        "think": False,
        "options": {
            "temperature": temperature,
            "num_predict": num_predict,
        },
    }
    r = requests.post(url, json=payload, timeout=240)
    r.raise_for_status()
    return (r.json().get("message") or {}).get("content", "")


def strip_code(text):
    text = (text or "").strip()
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL | re.IGNORECASE).strip()

    m = re.search(r"```(?:python)?\s*(.*?)```", text, flags=re.DOTALL | re.IGNORECASE)
    if m:
        text = m.group(1).strip()

    text = text.replace("```python", "").replace("```", "").strip()

    prefixes = [
        "Here is the solution:",
        "Here's the solution:",
        "Solution:",
        "The solution is:",
        "Answer:",
    ]
    for p in prefixes:
        if text.lower().startswith(p.lower()):
            text = text[len(p):].strip()

    return text.strip()


def get_field(row, *names, default=""):
    for n in names:
        if n in row and row[n] is not None:
            return row[n]
    return default


def normalize_tests(value):
    if value is None:
        return []
    if isinstance(value, list):
        return value
    if isinstance(value, str):
        try:
            parsed = json.loads(value)
            if isinstance(parsed, list):
                return parsed
        except Exception:
            pass
        return [value]
    return list(value)


def build_prompt(row):
    prompt = get_field(row, "prompt", "text", default="")
    tests = normalize_tests(get_field(row, "test_list", "tests", default=[]))

    test_text = "\n".join(tests[:3])

    return (
        "Solve the following Python programming task.\n"
        "Return a complete Python solution with the required function definitions.\n"
        "Do not include markdown or explanation.\n\n"
        f"Task:\n{prompt}\n\n"
        f"Examples/tests that must pass:\n{test_text}\n"
    )


def run_tests(code, tests, test_imports=None, timeout=5.0):
    test_imports = test_imports or []
    tests = tests or []

    full_code = ""
    if isinstance(test_imports, list):
        full_code += "\n".join(test_imports) + "\n"
    elif isinstance(test_imports, str):
        full_code += test_imports + "\n"

    full_code += "\n" + code + "\n\n"
    full_code += "\n".join(tests) + "\n"

    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, encoding="utf-8") as f:
        f.write(full_code)
        path = f.name

    try:
        cp = subprocess.run(
            ["python", path],
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        passed = cp.returncode == 0
        result = ""
        if not passed:
            result = (cp.stderr or cp.stdout or "").strip()
        return passed, result[:1000]
    except subprocess.TimeoutExpired:
        return False, "timeout"
    except Exception as e:
        return False, repr(e)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="qwen3:8b")
    ap.add_argument("--host", default="http://127.0.0.1:11434")
    ap.add_argument("--limit", type=int, default=20)
    ap.add_argument("--temperature", type=float, default=0.2)
    ap.add_argument("--num-predict", type=int, default=768)
    ap.add_argument("--split", default="test")
    ap.add_argument("--out-dir", default="outputs/11_mbpp")
    args = ap.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    try:
        ds = load_dataset("google-research-datasets/mbpp", "sanitized", split=args.split)
    except Exception:
        ds = load_dataset("mbpp", "sanitized", split=args.split)

    rows = []
    details = []

    selected = list(ds)[: args.limit]

    for idx, row in enumerate(tqdm(selected, desc=f"MBPP {args.model}")):
        task_id = get_field(row, "task_id", default=str(idx))
        prompt = build_prompt(row)
        tests = normalize_tests(get_field(row, "test_list", "tests", default=[]))
        test_imports = normalize_tests(get_field(row, "test_imports", default=[]))

        t0 = time.time()
        raw = ""
        error = ""

        try:
            raw = call_ollama_chat(
                prompt=prompt,
                model=args.model,
                host=args.host,
                temperature=args.temperature,
                num_predict=args.num_predict,
            )
            code = strip_code(raw)
        except Exception as e:
            code = ""
            error = repr(e)

        elapsed = time.time() - t0

        passed, result = run_tests(code, tests, test_imports=test_imports, timeout=5.0)

        item = {
            "task_id": task_id,
            "model": args.model,
            "elapsed_sec": round(elapsed, 3),
            "error": error,
            "passed": bool(passed),
            "result": result,
            "prompt": get_field(row, "prompt", "text", default=""),
            "raw_response": raw,
            "code": code,
            "tests": json.dumps(tests, ensure_ascii=False),
        }

        rows.append(item)
        details.append(item)

    df = pd.DataFrame(rows)
    passed_count = int(df["passed"].sum())
    failed_count = int((~df["passed"]).sum())
    pass_at_1 = passed_count / len(df) if len(df) else 0.0

    summary = {
        "benchmark": f"MBPP-{args.limit}",
        "split": args.split,
        "model": args.model,
        "task_count": int(len(df)),
        "passed_count": passed_count,
        "failed_count": failed_count,
        "pass_at_1": pass_at_1,
        "avg_elapsed_sec": float(df["elapsed_sec"].mean()) if len(df) else 0.0,
    }

    safe_model = args.model.replace(":", "_").replace("/", "_")
    prefix = out_dir / f"{safe_model}_mbpp_{args.limit}"

    df.to_csv(str(prefix) + "_detailed_results.csv", index=False, encoding="utf-8")
    df.to_csv(str(prefix) + "_generations.csv", index=False, encoding="utf-8")
    df[df["passed"] == False].to_csv(str(prefix) + "_failed_tasks.csv", index=False, encoding="utf-8")
    pd.DataFrame([summary]).to_csv(str(prefix) + "_summary.csv", index=False, encoding="utf-8")

    print("SUMMARY:")
    for k, v in summary.items():
        print(f"{k}: {v}")

    print("\nFAILED TASKS:")
    failed = df[df["passed"] == False]
    if len(failed):
        print(failed[["task_id", "elapsed_sec", "result", "raw_response"]].to_string(index=False, max_colwidth=250))
    else:
        print("No failed tasks.")

    print("\nSAVED_PREFIX:", prefix)


if __name__ == "__main__":
    main()
