#!/usr/bin/env bash
# Run one of the strengthening conditions for all 50 instances.
# Usage:
#   CONDITION=a1c_control bash tools/run_strengthening_batch.sh
#   CONDITION=a1_run2     bash tools/run_strengthening_batch.sh
#   CONDITION=a1b_run2    bash tools/run_strengthening_batch.sh
set -u

cd ~/llm_agent_reliability
source .venv/bin/activate

CONDITION="${CONDITION:-a1c_control}"
MANIFEST="${MANIFEST:-outputs/13_human_prompt_ablation/tables/human_prompt_50_instance_manifest.csv}"
START_AT="${START_AT:-1}"
LIMIT="${LIMIT:-50}"
RUN_TIMEOUT_SECONDS="${RUN_TIMEOUT_SECONDS:-900}"
FORCE="${FORCE:-0}"

case "$CONDITION" in
  a1_run2)     MODEL_TAG="qwen3_8b_human_prompt_v3_run2"      ;;
  a1b_run2)    MODEL_TAG="qwen25coder_7b_human_prompt_v3_run2" ;;
  a1c_control) MODEL_TAG="qwen3_8b_textbased_human_prompt_v3"  ;;
  *) echo "Unknown CONDITION=$CONDITION"; exit 1 ;;
esac

META_DIR="outputs/22_q1_strengthening/${CONDITION}/runs/meta"

echo "===== STRENGTHENING BATCH ====="
echo "CONDITION=$CONDITION"
echo "MODEL_TAG=$MODEL_TAG"
echo "MANIFEST=$MANIFEST"
echo "START_AT=$START_AT  LIMIT=$LIMIT"
echo "RUN_TIMEOUT_SECONDS=$RUN_TIMEOUT_SECONDS"
echo "FORCE=$FORCE"
echo "==============================="

python - <<PY > /tmp/strengthening_instances.txt
import pandas as pd
manifest = "$MANIFEST"
start_at = int("$START_AT")
limit = int("$LIMIT")
df = pd.read_csv(manifest, dtype=str).fillna("")
ids = df["instance_id"].drop_duplicates().tolist()
for i, iid in enumerate(ids[start_at-1:start_at-1+limit], start=start_at):
    print(f"{i}\t{iid}")
PY

TOTAL=$(wc -l < /tmp/strengthening_instances.txt)
echo "Instances to process: $TOTAL"

DONE=0; SKIPPED=0; FAILED=0
START_EPOCH=$(date +%s)

while IFS=$'\t' read -r IDX INSTANCE_ID; do
  SAFE_ID="${INSTANCE_ID//\//_}"
  SAFE_ID="${SAFE_ID//:/_}"
  ANALYSIS_PATH="$META_DIR/${SAFE_ID}.${MODEL_TAG}.analysis.json"

  echo ""
  echo "================================================================================"
  echo "[$CONDITION] RUN $IDX/$TOTAL : $INSTANCE_ID"
  NOW=$(date +%s); ELAPSED=$(( NOW - START_EPOCH ))
  if [ $DONE -gt 0 ]; then
    RATE=$(echo "scale=2; $DONE / $ELAPSED" | bc 2>/dev/null || echo "?")
    echo "  Elapsed=${ELAPSED}s  Done=$DONE  Rate=${RATE}/s"
  fi
  echo "================================================================================"

  if [ "$FORCE" != "1" ] && [ -s "$ANALYSIS_PATH" ]; then
    echo "SKIP_EXISTING=$ANALYSIS_PATH"
    SKIPPED=$((SKIPPED+1))
    continue
  fi

  docker rm -f $(docker ps -aq --filter "name=minisweagent") 2>/dev/null || true

  CONDITION="$CONDITION" RUN_TIMEOUT_SECONDS="$RUN_TIMEOUT_SECONDS" \
    bash tools/run_strengthening_one.sh "$INSTANCE_ID"

  python tools/extract_strengthening_prediction.py \
    --instance "$INSTANCE_ID" \
    --condition "$CONDITION"

  CONDITION="$CONDITION" bash tools/eval_strengthening_one.sh "$INSTANCE_ID"

  DONE=$((DONE+1))
  echo "DONE_INSTANCE=$INSTANCE_ID  total_done=$DONE"
done < /tmp/strengthening_instances.txt

docker rm -f $(docker ps -aq --filter "name=minisweagent") 2>/dev/null || true

END_EPOCH=$(date +%s)
TOTAL_TIME=$(( END_EPOCH - START_EPOCH ))
echo ""
echo "===== BATCH COMPLETE ====="
echo "CONDITION=$CONDITION"
echo "DONE=$DONE  SKIPPED=$SKIPPED"
echo "TOTAL_TIME=${TOTAL_TIME}s"
echo "=========================="
