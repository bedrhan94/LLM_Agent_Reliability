#!/usr/bin/env bash
set -u
cd ~/llm_agent_reliability
source .venv/bin/activate

INSTANCE_ID="${1:-}"
CONDITION="${CONDITION:-a1c_control}"

case "$CONDITION" in
  a1_run2)     MODEL_TAG="qwen3_8b_human_prompt_v3_run2"      ;;
  a1b_run2)    MODEL_TAG="qwen25coder_7b_human_prompt_v3_run2" ;;
  a1c_control) MODEL_TAG="qwen3_8b_textbased_human_prompt_v3"  ;;
  *) echo "Unknown CONDITION=$CONDITION"; exit 1 ;;
esac

SAFE_ID="${INSTANCE_ID//\//_}"
SAFE_ID="${SAFE_ID//:/_}"
BASE="outputs/22_q1_strengthening/${CONDITION}"

PRED_PATH="$BASE/runs/predictions/${SAFE_ID}.${MODEL_TAG}.predictions.jsonl"
REPORT_DIR="$BASE/reports/${SAFE_ID}"
RUN_ID="${CONDITION}_${MODEL_TAG}"

if [ ! -s "$PRED_PATH" ]; then
  echo "NO_PRED_FILE: $PRED_PATH"
  exit 0
fi

# Skip empty patches
PATCH_CONTENT=$(python3 -c "import json; d=json.load(open('$PRED_PATH')); print(d.get('model_patch','').strip())")
if [ -z "$PATCH_CONTENT" ]; then
  echo "EMPTY_PATCH: skipping eval for $INSTANCE_ID"
  exit 0
fi

mkdir -p "$REPORT_DIR"

python -m swebench.harness.run_evaluation \
  --dataset_name princeton-nlp/SWE-bench_Lite \
  --split test \
  --instance_ids "$INSTANCE_ID" \
  --predictions_path "$PRED_PATH" \
  --max_workers 1 \
  --run_id "$RUN_ID" \
  --report_dir "$REPORT_DIR" \
  --cache_level instance

echo "EVAL_DONE=$INSTANCE_ID CONDITION=$CONDITION"
