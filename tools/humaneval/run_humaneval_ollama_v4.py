# -*- coding: utf-8 -*-
import argparse
import json
import re
import textwrap
import time
from pathlib import Path

import pandas as pd
import requests
from tqdm import tqdm
from human_eval.data import read_problems, write_jsonl


def call_ollama_chat(prompt, model, host, temperature, num_predict):
    url = host.rstrip("/") + "/api/chat"
    payload = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": "Return only Python code. No markdown. No explanation.",
            },
            {"role": "user", "content": prompt},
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


def strip_markdown(text):
    text = (text or "").strip()
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL | re.IGNORECASE).strip()

    # If there is a fenced code block, keep its content.
    m = re.search(r"```(?:python)?\s*(.*?)```", text, flags=re.DOTALL | re.IGNORECASE)
    if m:
        text = m.group(1).strip()

    # Remove remaining fence markers.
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

    return text


def extract_body(text):
    text = strip_markdown(text)
    if not text.strip():
        return "pass"

    lines = text.splitlines()
    first = lines[0].strip()

    # one-line full function
    if first.startswith("def ") and ":" in first and first.split(":", 1)[1].strip():
        return first.split(":", 1)[1].strip()

    # multi-line full function
    if first.startswith("def "):
        body_lines = []
        for line in lines[1:]:
            if not line.strip():
                body_lines.append("")
            elif line.startswith(" ") or line.startswith("\t"):
                body_lines.append(line)
            else:
                if body_lines:
                    break
        return textwrap.dedent("\n".join(body_lines)).strip("\n") or "pass"

    return text


def normalize_body(body):
    body = textwrap.dedent(body).strip("\n")
    if not body.strip():
        body = "pass"

    fixed = []
    for line in body.splitlines():
        if not line.strip():
            fixed.append("")
        else:
            fixed.append("    " + line.rstrip())
    return "\n" + "\n".join(fixed).rstrip() + "\n"


def compile_ok(task_prompt, completion):
    try:
        compile(task_prompt + completion, "<candidate>", "exec")
        return True, ""
    except Exception as e:
        return False, f"{type(e).__name__}: {e}"


def choose_completion(task_prompt, raw):
    body = extract_body(raw)

    candidates = []

    # Normal form.
    candidates.append(normalize_body(body))

    # If model produced over-indented body, remove 4 spaces from 8-space lines.
    reduced = []
    for line in body.splitlines():
        if line.startswith("        "):
            reduced.append(line[4:])
        else:
            reduced.append(line)
    candidates.append(normalize_body("\n".join(reduced)))

    # Last resort, raw markdown-stripped text normalized.
    candidates.append(normalize_body(strip_markdown(raw)))

    # Fallback.
    candidates.append("\n    pass\n")

    seen = set()
    errors = []
    for c in candidates:
        if c in seen:
            continue
        seen.add(c)
        ok, err = compile_ok(task_prompt, c)
        if ok:
            return c, "compile_ok", ""
        errors.append(err)

    return "\n    pass\n", "fallback_pass", " | ".join(errors[:4])


def build_prompt(task_prompt):
    return (
        "Complete the following Python function.\n"
        "The function signature and docstring are already provided.\n"
        "Return only the missing implementation code.\n"
        "Do not repeat the function definition.\n"
        "Do not use markdown.\n"
        "Do not explain.\n\n"
        f"{task_prompt}\n"
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="qwen3:8b")
    ap.add_argument("--host", default="http://127.0.0.1:11434")
    ap.add_argument("--limit", type=int, default=20)
    ap.add_argument("--temperature", type=float, default=0.0)
    ap.add_argument("--num-predict", type=int, default=512)
    ap.add_argument("--out-dir", default="outputs/10_humaneval")
    args = ap.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    problems = read_problems()
    task_ids = list(problems.keys())[: args.limit]

    subset_problem_path = out_dir / f"humaneval_{args.limit}_problems.jsonl"
    write_jsonl(str(subset_problem_path), [problems[tid] for tid in task_ids])

    samples = []
    rows = []

    for task_id in tqdm(task_ids, desc=f"Generating HumanEval {args.model}"):
        problem = problems[task_id]
        prompt = build_prompt(problem["prompt"])

        t0 = time.time()
        raw = ""
        error = ""
        status = ""
        post_error = ""

        try:
            raw = call_ollama_chat(prompt, args.model, args.host, args.temperature, args.num_predict)
            completion, status, post_error = choose_completion(problem["prompt"], raw)
        except Exception as e:
            completion = "\n    pass\n"
            error = repr(e)
            status = "call_error"

        elapsed = time.time() - t0

        samples.append({"task_id": task_id, "completion": completion})
        rows.append({
            "task_id": task_id,
            "model": args.model,
            "elapsed_sec": round(elapsed, 3),
            "error": error,
            "postprocess_status": status,
            "postprocess_error": post_error,
            "raw_response": raw,
            "completion": completion,
        })

    safe_model = args.model.replace(":", "_").replace("/", "_")
    sample_path = out_dir / f"{safe_model}_humaneval_{args.limit}_samples.jsonl"
    csv_path = out_dir / f"{safe_model}_humaneval_{args.limit}_generations.csv"

    write_jsonl(str(sample_path), samples)
    pd.DataFrame(rows).to_csv(csv_path, index=False, encoding="utf-8")

    print("SAVED_PROBLEM_JSONL:", subset_problem_path)
    print("SAVED_SAMPLE_JSONL:", sample_path)
    print("SAVED_GENERATIONS_CSV:", csv_path)
    print("TASK_COUNT:", len(samples))


if __name__ == "__main__":
    main()
