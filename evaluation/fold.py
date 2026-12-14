"""Folds the designed sequences with ESMFold. Generates one PDB file per sequence.
"""
import argparse
import os
import sys

import pandas as pd
import torch
from transformers import AutoTokenizer, EsmForProteinFolding

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL = os.path.join(ROOT, 'frameflow', 'weights', 'esmfold', 'esmfold_v1')

parser = argparse.ArgumentParser()
parser.add_argument('out')
parser.add_argument('--trunk', choices=['cpu', 'mps'], default='cpu')
args = parser.parse_args()
if args.trunk == 'mps' and os.environ.get('PYTORCH_ENABLE_MPS_FALLBACK') != '1':
    sys.exit('--trunk mps needs PYTORCH_ENABLE_MPS_FALLBACK=1 in the environment when python starts')
if args.trunk == 'mps' and not torch.backends.mps.is_available():
    sys.exit('--trunk mps needs the Mac GPU')


def to(x, device):
    """Moves the tensors inside nested dicts, lists, and tuples."""
    if torch.is_tensor(x):
        return x.to(device)
    if isinstance(x, dict):
        return {k: to(v, device) for k, v in x.items()}
    if isinstance(x, tuple) and hasattr(x, '_fields'):
        return type(x)(*[to(v, device) for v in x])
    if isinstance(x, (list, tuple)):
        return type(x)(to(v, device) for v in x)
    return x


tokenizer = AutoTokenizer.from_pretrained(MODEL)
model = EsmForProteinFolding.from_pretrained(MODEL, low_cpu_mem_usage=True).float().eval()
model.trunk.set_chunk_size(64)  # chunk to save memory
torch.set_grad_enabled(False)
if args.trunk == 'mps':
    model.trunk.to('mps')
    model.trunk.register_forward_pre_hook(lambda m, a, kw: (to(a, 'mps'), to(kw, 'mps')), with_kwargs=True)
    model.trunk.register_forward_hook(lambda m, a, output: to(output, 'cpu'))

for row in pd.read_csv(os.path.join(args.out, 'designs.csv')).itertuples():
    path = os.path.join(args.out, 'folded', row.backbone, f'seq_{row.k}.pdb')
    if os.path.exists(path):
        continue
    inputs = tokenizer([row.sequence], return_tensors='pt', add_special_tokens=False)
    text = model.output_to_pdb(model(**inputs))[0]
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w').write(text)
    print(path, flush=True)