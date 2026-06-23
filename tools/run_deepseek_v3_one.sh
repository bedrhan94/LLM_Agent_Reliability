#!/usr/bin/env bash
set -u

cd ~/llm_agent_reliability
source .venv/bin/activate

# OpenRouter API key
set -a; source .env; set +a
export OPENROUTER_API_KEY="${OPENROUTER_API_KEY:-}"
export MSWEA_COST_TRACKING='ignore_errors'

INSTANCE_ID="${1:-}"
RUN_TIMEOUT_SECONDS="${RUN_TIMEOUT_SECONDS:-900}"

if [ -z "$INSTANCE_ID" ]; then
  echo "Usage: bash tools/run_deepseek_v3_one.sh INSTANCE_ID"
  exit 1
fi

MODEL_TAG="${MODEL_TAG:-deepseek_v3_human_prompt_v3}"
RUN_DIR="outputs/16_q1_multimodel_runs/deepseek_v3/runs"
RAW_LOG_DIR="$RUN_DIR/raw_logs"
TRAJ_DIR="$RUN_DIR/raw_trajs"
PATCH_DIR="$RUN_DIR/patches"
PRED_DIR="$RUN_DIR/predictions"
META_DIR="$RUN_DIR/meta"

mkdir -p "$RAW_LOG_DIR" "$TRAJ_DIR" "$PATCH_DIR" "$PRED_DIR" "$META_DIR"

SAFE_ID="${INSTANCE_ID//\//_}"
SAFE_ID="${SAFE_ID//:/_}"

LOG_PATH="$RAW_LOG_DIR/${SAFE_ID}.${MODEL_TAG}.log"
TRAJ_PATH="$TRAJ_DIR/${SAFE_ID}.${MODEL_TAG}.traj.json"
STATUS_PATH="$META_DIR/${SAFE_ID}.${MODEL_TAG}.status.txt"

DEFAULT_TRAJ_1="$HOME/.config/mini-swe-agent/last_mini_run.traj.json"
DEFAULT_TRAJ_2="$HOME/.config/mini-swe-agent/last_swebench_single_run.traj.json"

echo "INSTANCE_ID=$INSTANCE_ID" | tee "$STATUS_PATH"
echo "MODEL_TAG=$MODEL_TAG" | tee -a "$STATUS_PATH"
echo "START_TIME=$(date -Iseconds)" | tee -a "$STATUS_PATH"
echo "LOG_PATH=$LOG_PATH" | tee -a "$STATUS_PATH"
echo "TRAJ_PATH=$TRAJ_PATH" | tee -a "$STATUS_PATH"
echo "RUN_TIMEOUT_SECONDS=$RUN_TIMEOUT_SECONDS" | tee -a "$STATUS_PATH"

echo "Cleaning old minisweagent containers..." | tee -a "$STATUS_PATH"
docker rm -f $(docker ps -aq --filter "name=minisweagent") 2>/dev/null || true

rm -f "$DEFAULT_TRAJ_1" "$DEFAULT_TRAJ_2"

echo "Running DeepSeek V3 via OpenRouter..." | tee -a "$STATUS_PATH"

set +e
timeout "${RUN_TIMEOUT_SECONDS}s" mini-extra swebench-single \
  --subset lite \
  --split test \
  --model openrouter/deepseek/deepseek-chat \
  -i "$INSTANCE_ID" \
  -c "configs/mini_swebench_openrouter_deepseek_v3_human_prompt_v3.yaml" \
  -o "$TRAJ_PATH" \
  2>&1 | tee "$LOG_PATH"

RUN_EXIT=${PIPESTATUS[0]}
set -e

echo "RUN_EXIT=$RUN_EXIT" | tee -a "$STATUS_PATH"
echo "END_TIME=$(date -Iseconds)" | tee -a "$STATUS_PATH"

if [ ! -s "$TRAJ_PATH" ] && [ -f "$DEFAULT_TRAJ_1" ]; then
  cp "$DEFAULT_TRAJ_1" "$TRAJ_PATH"
  echo "COPIED_DEFAULT_TRAJ=$DEFAULT_TRAJ_1" | tee -a "$STATUS_PATH"
elif [ ! -s "$TRAJ_PATH" ] && [ -f "$DEFAULT_TRAJ_2" ]; then
  cp "$DEFAULT_TRAJ_2" "$TRAJ_PATH"
  echo "COPIED_DEFAULT_TRAJ=$DEFAULT_TRAJ_2" | tee -a "$STATUS_PATH"
fi

echo ""
echo "DONE_DEEPSEEK_V3_SINGLE_RUN"
echo "RUN_EXIT=$RUN_EXIT"
echo "LOG_PATH=$LOG_PATH"
echo "TRAJ_PATH=$TRAJ_PATH"

exit 0
