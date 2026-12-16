#!/bin/sh
# Trains one model from scratch and saves a moving average of its weights as ema099.ckpt.
# IMPORTANT: setup_env.sh and prepare_data.sh must be run first before running this.
set -eu
name="$1" seed="$2" steps="$3"
shift 3
cd "$(dirname "$0")/../frameflow"
export PYTHONPATH=. WANDB_MODE=disabled PYTORCH_ENABLE_MPS_FALLBACK=1
export PYTORCH_MPS_HIGH_WATERMARK_RATIO=0.7 PYTORCH_MPS_LOW_WATERMARK_RATIO=0.5
out="ckpt/$name-s$seed"
[ ! -e "$out" ] || { echo "$out exists" >&2; exit 1; }

../.venv/bin/python experiments/train_se3_flows.py -cn laptop experiment.seed="$seed" \
    experiment.wandb.offline=false experiment.checkpointer.dirpath="$out" \
    experiment.checkpointer.save_top_k=0 +experiment.checkpointer.every_n_train_steps="$steps" \
    +experiment.trainer.max_steps="$steps" "$@"

../.venv/bin/python - "$out" <<'PY'
import sys, torch

folder = sys.argv[1]
ckpt = torch.load(f'{folder}/last.ckpt', map_location='cpu', weights_only=False)
ckpt['state_dict'] = ckpt.pop('ema_state_dicts')['0.99']
del ckpt['optimizer_states']
torch.save(ckpt, f'{folder}/ema099.ckpt')
PY
