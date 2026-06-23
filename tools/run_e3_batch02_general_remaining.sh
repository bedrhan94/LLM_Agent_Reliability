#!/usr/bin/env bash
set -u

cd ~/llm_agent_reliability
source .venv/bin/activate
export MSWEA_COST_TRACKING='ignore_errors'

BATCH_DIR="outputs/12_swebench_expanded/e3_50_runs/batch_02"
IDS_FILE="$BATCH_DIR/batch_02_instance_ids.txt"
META_DIR="$BATCH_DIR/meta"
TRAJ_DIR="$BATCH_DIR/raw_trajs"
SUMMARY_PATH="$BATCH_DIR/batch_02_general_run_summary.tsv"

RUN_TIMEOUT_SECONDS="${RUN_TIMEOUT_SECONDS:-900}"
MODEL_TAG="qwen3_8b_general"

mkdir -p "$META_DIR" "$TRAJ_DIR"

echo -e "instance_id\trun_exit\tstatus\ttraj_path" > "$SUMMARY_PATH"

echo "BATCH=batch_02"
echo "IDS_FILE=$IDS_FILE"
echo "RUN_TIMEOUT_SECONDS=$RUN_TIMEOUT_SECONDS"
echo ""

while IFS= read -r INSTANCE_ID; do
  [ -z "$INSTANCE_ID" ] && continue
  [[ "$INSTANCE_ID" =~ ^# ]] && continue

  SAFE_ID="${INSTANCE_ID//\//_}"
  SAFE_ID="${SAFE_ID//:/_}"

  TRAJ_PATH="$TRAJ_DIR/${SAFE_ID}.${MODEL_TAG}.traj.json"

  if [ -f "$TRAJ_PATH" ] && [ "${FORCE_RERUN:-0}" != "1" ]; then
    echo "SKIP existing trajectory: $INSTANCE_ID"
    echo -e "$INSTANCE_ID\t0\tskipped_existing\t$TRAJ_PATH" >> "$SUMMARY_PATH"
    continue
  fi

  echo ""
  echo "============================================================"
  echo "RUNNING: $INSTANCE_ID"
  echo "============================================================"

  set +e
  timeout "${RUN_TIMEOUT_SECONDS}s" bash tools/run_e3_batch02_general_one.sh "$INSTANCE_ID"
  RUN_EXIT=$?
  set -e

  if [ "$RUN_EXIT" = "0" ]; then
    STATUS="completed"
  elif [ "$RUN_EXIT" = "124" ]; then
    STATUS="timeout"
  else
    STATUS="failed_or_interrupted"
  fi

  echo -e "$INSTANCE_ID\t$RUN_EXIT\t$STATUS\t$TRAJ_PATH" >> "$SUMMARY_PATH"

  echo "FINISHED: $INSTANCE_ID"
  echo "RUN_EXIT=$RUN_EXIT"
  echo "STATUS=$STATUS"

done < "$IDS_FILE"

echo ""
echo "BATCH_02_GENERAL_RUN_SUMMARY:"
cat "$SUMMARY_PATH"
