#!/usr/bin/env bash
set -u

cd ~/llm_agent_reliability
source .venv/bin/activate
export MSWEA_COST_TRACKING='ignore_errors'

INSTANCE_ID="${1:-}"
RUN_TIMEOUT_SECONDS="${RUN_TIMEOUT_SECONDS:-900}"

if [ -z "$INSTANCE_ID" ]; then
  echo "Usage: bash tools/run_e3_batch01_general_one.sh INSTANCE_ID"
  exit 1
fi

MODEL_TAG="qwen3_8b_general"
BATCH_DIR="outputs/12_swebench_expanded/e3_50_runs/batch_01"
RAW_LOG_DIR="$BATCH_DIR/raw_logs"
TRAJ_DIR="$BATCH_DIR/raw_trajs"
PRED_DIR="$BATCH_DIR/predictions"
PATCH_DIR="$BATCH_DIR/patches"
META_DIR="$BATCH_DIR/meta"

mkdir -p "$RAW_LOG_DIR" "$TRAJ_DIR" "$PRED_DIR" "$PATCH_DIR" "$META_DIR"

SAFE_ID="${INSTANCE_ID//\//_}"
SAFE_ID="${SAFE_ID//:/_}"

LOG_PATH="$RAW_LOG_DIR/${SAFE_ID}.${MODEL_TAG}.log"
TRAJ_PATH="$TRAJ_DIR/${SAFE_ID}.${MODEL_TAG}.traj.json"
STATUS_PATH="$META_DIR/${SAFE_ID}.${MODEL_TAG}.status.txt"

echo "INSTANCE_ID=$INSTANCE_ID" | tee "$STATUS_PATH"
echo "START_TIME=$(date -Iseconds)" | tee -a "$STATUS_PATH"
echo "LOG_PATH=$LOG_PATH" | tee -a "$STATUS_PATH"
echo "TRAJ_PATH=$TRAJ_PATH" | tee -a "$STATUS_PATH"
echo "RUN_TIMEOUT_SECONDS=$RUN_TIMEOUT_SECONDS" | tee -a "$STATUS_PATH"

echo "Cleaning old minisweagent containers..." | tee -a "$STATUS_PATH"
docker rm -f $(docker ps -aq --filter "name=minisweagent") 2>/dev/null || true

echo "Running mini-extra swebench-single..." | tee -a "$STATUS_PATH"

set +e
timeout "${RUN_TIMEOUT_SECONDS}s" mini-extra swebench-single \
  --subset lite \
  --split test \
  --model ollama_chat/qwen3:8b \
  -i "$INSTANCE_ID" \
  -c configs/mini_swebench_ollama_qwen3_8b_general.yaml \
  -o "$TRAJ_PATH" \
  2>&1 | tee "$LOG_PATH"

RUN_EXIT=${PIPESTATUS[0]}
set -e

echo "RUN_EXIT=$RUN_EXIT" | tee -a "$STATUS_PATH"
echo "END_TIME=$(date -Iseconds)" | tee -a "$STATUS_PATH"

DEFAULT_TRAJ="$HOME/.config/mini-swe-agent/last_swebench_single_run.traj.json"

if [ ! -s "$TRAJ_PATH" ] && [ -f "$DEFAULT_TRAJ" ]; then
  cp "$DEFAULT_TRAJ" "$TRAJ_PATH"
  echo "COPIED_DEFAULT_TRAJ=$DEFAULT_TRAJ" | tee -a "$STATUS_PATH"
fi

echo ""
echo "DONE_SINGLE_RUN"
echo "RUN_EXIT=$RUN_EXIT"
echo "LOG_PATH=$LOG_PATH"
echo "TRAJ_PATH=$TRAJ_PATH"
