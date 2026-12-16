"""Saves an ema099.ckpt as two files: <prefix>.pt and <prefix>.yaml.

- The .pt file holds only the weights and the step, so torch.load(weights_only=True) reads it.
- The .yaml file is the training configuration.
"""
import os
import sys

import torch
from omegaconf import OmegaConf

ckpt, prefix = sys.argv[1:]
cfg = OmegaConf.load(os.path.join(os.path.dirname(ckpt), 'config.yaml'))
cfg.experiment.wandb.name = None
cfg.experiment.wandb.entity = None
cfg.experiment.wandb.save_dir = None
cfg.experiment.checkpointer.dirpath = None
text = OmegaConf.to_yaml(cfg)
if ': /' in text:
    sys.exit('an absolute path is left in the configuration')
open(prefix + '.yaml', 'w').write(text)

saved = torch.load(ckpt, map_location='cpu', weights_only=False)
torch.save({'state_dict': saved['state_dict'], 'step': saved['global_step']}, prefix + '.pt')
