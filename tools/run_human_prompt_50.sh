#!/usr/bin/env bash
set -u

cd ~/llm_agent_reliability
source .venv/bin/activate

MODEL_TAG="${MODEL_TAG:-qwen3_8b_human_prompt_v3}"
MANIFEST="${MANIFEST:-outputs/13_human_prompt_ablation/tables/human_prompt_50_instance_manifest.csv}"
START_AT="${START_AT:-1}"
LIMIT="${LIMIT:-50}"

echo "MODEL_TAG=$MODEL_TAG"
echo "MANIFEST=$MANIFEST"
echo "START_AT=$START_AT"
echo "LIMIT=$LIMIT"

python - <<PY > /tmp/human_prompt_instances.txt
import pandas as pd
manifest = "$MANIFEST"
start_at = int("$START_AT")
limit = int("$LIMIT")
df = pd.read_csv(manifest, dtype=str).fillna("")
ids = df["instance_id"].drop_duplicates().tolist()
for i, iid in enumerate(ids[start_at-1:start_at-1+limit], start=start_at):
    print(f"{i}\t{iid}")
PY

while IFS=$'\t' read -r IDX INSTANCE_ID; do
  echo ""
  echo "================================================================================"
  echo "HUMAN PROMPT RUN $IDX : $INSTANCE_ID"
  echo "================================================================================"

  docker rm -f $(docker ps -aq --filter "name=minisweagent") 2>/dev/null || true

  MODEL_TAG="$MODEL_TAG" bash tools/run_human_prompt_one.sh "$INSTANCE_ID"

  python tools/extract_human_prompt_prediction.py \
    --instance "$INSTANCE_ID" \
    --model-tag "$MODEL_TAG"

  MODEL_TAG="$MODEL_TAG" bash tools/eval_human_prompt_one.sh "$INSTANCE_ID"

  echo "DONE_INSTANCE=$INSTANCE_ID"
done < /tmp/human_prompt_instances.txt

echo ""
echo "DONE_HUMAN_PROMPT_BATCH"
