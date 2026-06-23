#!/usr/bin/env bash
set -u

cd ~/llm_agent_reliability
source .venv/bin/activate

BATCH="batch_01"
IDS_FILE="outputs/12_swebench_expanded/e3_50_runs/${BATCH}/${BATCH}_instance_ids.txt"
TRACKER="outputs/12_swebench_expanded/e3_50_tables/e3_next30_status_tracker.csv"
RUN_TIMEOUT_SECONDS="${RUN_TIMEOUT_SECONDS:-900}"
export RUN_TIMEOUT_SECONDS

echo "BATCH=$BATCH"
echo "IDS_FILE=$IDS_FILE"
echo "RUN_TIMEOUT_SECONDS=$RUN_TIMEOUT_SECONDS"

while read -r INSTANCE_ID; do
  [ -z "$INSTANCE_ID" ] && continue

  STATUS=$(python - <<PY
import pandas as pd
df = pd.read_csv("$TRACKER", dtype=str).fillna("")
row = df[df["instance_id"] == "$INSTANCE_ID"]
if len(row):
    print(row.iloc[0].get("e3_general_status", ""))
else:
    print("")
PY
)

  if [ "$STATUS" = "completed" ]; then
    echo ""
    echo "SKIP already completed: $INSTANCE_ID"
    continue
  fi

  echo ""
  echo "============================================================"
  echo "RUNNING: $INSTANCE_ID"
  echo "============================================================"

  bash tools/run_e3_batch01_general_one.sh "$INSTANCE_ID"

  echo ""
  echo "EXTRACTING PATCH/PREDICTION: $INSTANCE_ID"
  python tools/e3_extract_patch_and_prediction.py \
    --instance "$INSTANCE_ID" \
    --batch "$BATCH" || true

  echo ""
  echo "Cleaning minisweagent containers after instance..."
  docker rm -f $(docker ps -aq --filter "name=minisweagent") 2>/dev/null || true

done < "$IDS_FILE"

echo ""
echo "DONE batch_01 remaining general runs."
