#!/usr/bin/env bash
set -u

cd ~/llm_agent_reliability
source .venv/bin/activate

INSTANCE_ID="${1:-}"
MODEL_TAG="${MODEL_TAG:-deepseek_v3_human_prompt_v3}"
RUN_DIR="outputs/16_q1_multimodel_runs/deepseek_v3/runs"
REPORT_DIR="outputs/16_q1_multimodel_runs/deepseek_v3/reports"

if [ -z "$INSTANCE_ID" ]; then
  echo "Usage: bash tools/eval_deepseek_v3_one.sh INSTANCE_ID"
  exit 1
fi

SAFE_ID="${INSTANCE_ID//\//_}"
SAFE_ID="${SAFE_ID//:/_}"

PRED_PATH="$RUN_DIR/predictions/${SAFE_ID}.${MODEL_TAG}.predictions.jsonl"
mkdir -p "$REPORT_DIR/$INSTANCE_ID"

if [ ! -s "$PRED_PATH" ]; then
  echo "NO_NONEMPTY_PREDICTION=$PRED_PATH"
  exit 0
fi

RUN_ID="${MODEL_TAG}_${SAFE_ID}"

python -m swebench.harness.run_evaluation \
  --dataset_name princeton-nlp/SWE-bench_Lite \
  --split test \
  --instance_ids "$INSTANCE_ID" \
  --predictions_path "$PRED_PATH" \
  --max_workers 1 \
  --run_id "$RUN_ID" \
  --report_dir "$REPORT_DIR/$INSTANCE_ID"

echo "EVAL_DONE"
echo "RUN_ID=$RUN_ID"
echo "REPORT_DIR=$REPORT_DIR/$INSTANCE_ID"
