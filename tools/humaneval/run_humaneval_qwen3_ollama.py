# -*- coding: utf-8 -*-
"""
HumanEval generation with Ollama chat API and compile-checked postprocess.

Outputs:
- outputs/10_humaneval/<model>_humaneval_<N>_samples.jsonl
- outputs/10_humaneval/<model>_humaneval_<N>_generations.csv
- outputs/10_humaneval/humaneval_<N>_problems.jsonl
"""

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


def call_ollama_chat(prompt: str, model: str, host: str, temperature: float, num_predict: int) -> str:
    url = host.rstrip("/") + "/api/chat"
    payload = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are a Python coding assistant. "
                    "Return only executable Python code. "
                    "No markdown. No explanation."
                ),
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


def strip_markdown(text: str) -> str:
    text = (text or "").strip()
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL | re.IGNORECASE).strip()

    if "```" in text:
        text = re.sub(r"^```(?:python)?", "", text, flags=re.IGNORECASE).strip()
        text = re.sub(r"```$", "", text).strip()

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


def body_from_full_def(text: str) -> str:
    lines = text.splitlines()
    if not lines:
        return ""

    first = lines[0].strip()

    # one-line: def f(...): return x
    if first.startswith("def ") and ":" in first and first.split(":", 1)[1].strip():
        return first.split(":", 1)[1].strip()

    # multi-line def
    if first.startswith("def "):
        body = []
        for line in lines[1:]:
            if not line.strip():
                body.append("")
            elif line.startswith(" ") or line.startswith("\t"):
                body.append(line)
            else:
                if body:
                    break
        return textwrap.dedent("\n".join(body)).strip("\n")

    return text


def indent_body(text: str) -> str:
    text = textwrap.dedent(text).strip("\n")
    if not text.strip():
        return "\n    pass\n"

    fixed = []
    for line in text.splitlines():
        if not line.strip():
            fixed.append("")
        else:
            fixed.append("    " + line.rstrip())
    return "\n" + "\n".join(fixed).rstrip() + "\n"


def reduce_overindent_then_indent(text: str) -> str:
    """
    Some outputs have first top-level line at col 0, inner lines at 8 spaces.
    This normalizes positive indentation by removing 4 spaces when possible.
    """
    lines = text.strip("\n").splitlines()
    norm = []
    for line in lines:
        if line.startswith("        "):
            norm.append(line[4:])
        else:
            norm.append(line)
    return indent_body("\n".join(norm))


def candidate_completions(raw: str):
    raw = strip_markdown(raw)
    body = body_from_full_def(raw)

    candidates = []

    # Candidate 1: raw body as-is, but ensure leading newline.
    if raw.strip():
        candidates.append("\n" + raw.strip("\n") + "\n")

    # Candidate 2: full-def body extraction then indent.
    if body.strip():
        candidates.append(indent_body(body))

    # Candidate 3: reduce likely overindent then indent.
    if body.strip():
        candidates.append(reduce_overindent_then_indent(body))

    # Candidate 4: simple dedent + indent raw.
    if raw.strip():
        candidates.append(indent_body(raw))

    candidates.append("\n    pass\n")

    # Deduplicate while preserving order.
    seen = set()
    out = []
    for c in candidates:
        if c not in seen:
            seen.add(c)
            out.append(c)
    return out


def choose_completion(task_prompt: str, raw: str):
    errors = []
    for c in candidate_completions(raw):
        code = task_prompt + c
        try:
            compile(code, "<humaneval_candidate>", "exec")
            return c, "compile_ok", ""
        except Exception as e:
            errors.append(f"{type(e).__name__}: {e}")

    return "\n    pass\n", "fallback_pass", " | ".join(errors[:4])


def build_prompt(task_prompt: str) -> str:
    return (
        "Complete the following Python function.\n"
        "The function signature and docstring are already provided.\n"
        "Write the missing implementation only.\n"
        "Do not write 'pass'.\n"
        "Do not repeat the function definition.\n"
        "Return only executable Python code.\n\n"
        f"{task_prompt}\n"
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="qwen3:8b")
    ap.add_argument("--host", default="http://127.0.0.1:11434")
    ap.add_argument("--limit", type=int, default=20)
    ap.add_argument("--temperature", type=float, default=0.2)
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

    for task_id in tqdm(task_ids, desc="Generating HumanEval"):
        problem = problems[task_id]
        prompt = build_prompt(problem["prompt"])

        t0 = time.time()
        raw = ""
        error = ""
        postprocess_status = ""
        postprocess_error = ""

        try:
            raw = call_ollama_chat(
                prompt=prompt,
                model=args.model,
                host=args.host,
                temperature=args.temperature,
                num_predict=args.num_predict,
            )
            completion, postprocess_status, postprocess_error = choose_completion(problem["prompt"], raw)
        except Exception as e:
            completion = "\n    pass\n"
            error = repr(e)
            postprocess_status = "call_error"

        elapsed = time.time() - t0

        samples.append({
            "task_id": task_id,
            "completion": completion,
        })

        rows.append({
            "task_id": task_id,
            "model": args.model,
            "elapsed_sec": round(elapsed, 3),
            "error": error,
            "postprocess_status": postprocess_status,
            "postprocess_error": postprocess_error,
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
