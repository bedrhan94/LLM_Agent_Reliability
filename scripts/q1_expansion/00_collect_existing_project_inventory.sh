#!/usr/bin/env bash
set -euo pipefail

ROOT="$(pwd)"
OUT="$ROOT/outputs/15_q1_expansion_audit"
mkdir -p "$OUT"

echo "Project root: $ROOT"
echo "Audit output: $OUT"

{
  echo "=== DATE ==="
  date
  echo
  echo "=== ROOT FILES ==="
  find "$ROOT" -maxdepth 2 -type f | sed "s|$ROOT/||" | sort | head -300
  echo
  echo "=== OUTPUT DIRECTORIES ==="
  find "$ROOT/outputs" -maxdepth 3 -type d 2>/dev/null | sed "s|$ROOT/||" | sort || true
  echo
  echo "=== CSV FILES ==="
  find "$ROOT" -type f -name "*.csv" | sed "s|$ROOT/||" | sort
  echo
  echo "=== JSON / JSONL FILES ==="
  find "$ROOT" -type f \( -name "*.json" -o -name "*.jsonl" \) | sed "s|$ROOT/||" | sort
  echo
  echo "=== PATCH / DIFF FILES ==="
  find "$ROOT" -type f \( -name "*.patch" -o -name "*.diff" \) | sed "s|$ROOT/||" | sort
  echo
  echo "=== REPORT / MARKDOWN FILES ==="
  find "$ROOT" -type f \( -name "*.md" -o -name "*.txt" \) | sed "s|$ROOT/||" | sort
} | tee "$OUT/project_inventory.txt"

find "$ROOT" -type f -name "*.csv"   | sed "s|$ROOT/||" | sort > "$OUT/csv_files.txt" || true
find "$ROOT" -type f -name "*.json"  | sed "s|$ROOT/||" | sort > "$OUT/json_files.txt" || true
find "$ROOT" -type f -name "*.jsonl" | sed "s|$ROOT/||" | sort > "$OUT/jsonl_files.txt" || true
find "$ROOT" -type f \( -name "*.patch" -o -name "*.diff" \) | sed "s|$ROOT/||" | sort > "$OUT/patch_diff_files.txt" || true
find "$ROOT" -type f \( -name "*.md" -o -name "*.txt" \) | sed "s|$ROOT/||" | sort > "$OUT/report_text_files.txt" || true

echo "DONE: inventory written to $OUT"
