#!/usr/bin/env bash
# Unified single-instance runner for strengthening conditions:
#   CONDITION=a1_run2    → qwen3:8b, tool-calling
#   CONDITION=a1b_run2   → qwen2.5-coder:7b, textbased
#   CONDITION=a1c_control → qwen3:8b, textbased
set -u

cd ~/llm_agent_reliability
source .venv/bin/activate
export MSWEA_COST_TRACKING='ignore_errors'

INSTANCE_ID="${1:-}"
CONDITION="${CONDITION:-a1c_control}"
RUN_TIMEOUT_SECONDS="${RUN_TIMEOUT_SECONDS:-900}"

if [ -z "$INSTANCE_ID" ]; then
  echo "Usage: CONDITION=a1c_control bash tools/run_strengthening_one.sh INSTANCE_ID"
  exit 1
fi

case "$CONDITION" in
  a1_run2)
    MODEL_NAME="ollama_chat/qwen3:8b"
    MODEL_TAG="qwen3_8b_human_prompt_v3_run2"
    CONFIG="configs/mini_swebench_ollama_qwen3_8b_human_prompt_v3.yaml"
    ;;
  a1b_run2)
    MODEL_NAME="ollama_chat/qwen2.5-coder:7b"
    MODEL_TAG="qwen25coder_7b_human_prompt_v3_run2"
    CONFIG="configs/mini_swebench_ollama_qwen25coder_7b_human_prompt_v3.yaml"
    ;;
  a1c_control)
    MODEL_NAME="ollama_chat/qwen3:8b"
    MODEL_TAG="qwen3_8b_textbased_human_prompt_v3"
    CONFIG="configs/mini_swebench_ollama_qwen3_8b_textbased_human_prompt_v3.yaml"
    ;;
  *)
    echo "Unknown CONDITION=$CONDITION. Use a1_run2, a1b_run2, or a1c_control."
    exit 1
    ;;
esac

RUN_DIR="outputs/22_q1_strengthening/${CONDITION}/runs"
RAW_LOG_DIR="$RUN_DIR/raw_logs"
TRAJ_DIR="$RUN_DIR/raw_trajs"
META_DIR="$RUN_DIR/meta"

mkdir -p "$RAW_LOG_DIR" "$TRAJ_DIR" "$META_DIR"

SAFE_ID="${INSTANCE_ID//\//_}"
SAFE_ID="${SAFE_ID//:/_}"

LOG_PATH="$RAW_LOG_DIR/${SAFE_ID}.${MODEL_TAG}.log"
TRAJ_PATH="$TRAJ_DIR/${SAFE_ID}.${MODEL_TAG}.traj.json"
STATUS_PATH="$META_DIR/${SAFE_ID}.${MODEL_TAG}.status.txt"

DEFAULT_TRAJ_1="$HOME/.config/mini-swe-agent/last_mini_run.traj.json"
DEFAULT_TRAJ_2="$HOME/.config/mini-swe-agent/last_swebench_single_run.traj.json"

echo "CONDITION=$CONDITION"       | tee "$STATUS_PATH"
echo "INSTANCE_ID=$INSTANCE_ID"   | tee -a "$STATUS_PATH"
echo "MODEL_TAG=$MODEL_TAG"       | tee -a "$STATUS_PATH"
echo "MODEL_NAME=$MODEL_NAME"     | tee -a "$STATUS_PATH"
echo "CONFIG=$CONFIG"             | tee -a "$STATUS_PATH"
echo "START_TIME=$(date -Iseconds)" | tee -a "$STATUS_PATH"

docker rm -f $(docker ps -aq --filter "name=minisweagent") 2>/dev/null || true
rm -f "$DEFAULT_TRAJ_1" "$DEFAULT_TRAJ_2"

set +e
timeout "${RUN_TIMEOUT_SECONDS}s" mini-extra swebench-single \
  --subset lite \
  --split test \
  --model "$MODEL_NAME" \
  -i "$INSTANCE_ID" \
  -c "$CONFIG" \
  -o "$TRAJ_PATH" \
  </dev/null \
  2>&1 | tee "$LOG_PATH"
RUN_EXIT=${PIPESTATUS[0]}
set -e

echo "RUN_EXIT=$RUN_EXIT" | tee -a "$STATUS_PATH"
echo "END_TIME=$(date -Iseconds)" | tee -a "$STATUS_PATH"

if [ ! -s "$TRAJ_PATH" ] && [ -f "$DEFAULT_TRAJ_1" ]; then
  cp "$DEFAULT_TRAJ_1" "$TRAJ_PATH"
elif [ ! -s "$TRAJ_PATH" ] && [ -f "$DEFAULT_TRAJ_2" ]; then
  cp "$DEFAULT_TRAJ_2" "$TRAJ_PATH"
fi

echo "DONE_STRENGTHENING_SINGLE_RUN"
echo "CONDITION=$CONDITION"
echo "RUN_EXIT=$RUN_EXIT"
echo "LOG_PATH=$LOG_PATH"
echo "TRAJ_PATH=$TRAJ_PATH"
