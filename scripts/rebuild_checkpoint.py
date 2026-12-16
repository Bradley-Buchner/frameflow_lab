"""Rebuilds a checkpoint for the sampling script from two files: <prefix>.pt and
<prefix>.yaml.

Additionally writes ema099.ckpt and config.yaml into the appropriate folder.
"""
import os
import sys

import pytorch_lightning
import torch
from omegaconf import OmegaConf

prefix, folder = sys.argv[1:]
weights = torch.load(prefix + '.pt', weights_only=True)
os.makedirs(folder, exist_ok=True)
OmegaConf.save(OmegaConf.load(prefix + '.yaml'), f'{folder}/config.yaml')
torch.save({
    'state_dict': weights['state_dict'],
    'global_step': weights['step'],
    'pytorch-lightning_version': pytorch_lightning.__version__,
}, f'{folder}/ema099.ckpt')
