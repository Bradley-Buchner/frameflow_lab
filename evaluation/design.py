"""Designs 8 sequences per backbone with ProteinMPNN.
"""
import glob
import json
import os
import subprocess
import sys

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MPNN = os.path.join(ROOT, 'frameflow', 'weights', 'proteinmpnn')
samples, out = sys.argv[1:]

backbones = []
for path in glob.glob(os.path.join(samples, 'length_*', 'sample_*', 'sample.pdb')):
    folder = os.path.dirname(path)
    length = int(os.path.basename(os.path.dirname(folder)).split('_')[1])
    backbones.append((length, os.path.basename(folder), path))
backbones.sort()
if not backbones:
    sys.exit(f'no length_<L>/sample_<i>/sample.pdb under {samples}')

os.makedirs(out, exist_ok=True)
sys.path.insert(0, MPNN)
from protein_mpnn_utils import parse_PDB

with open(os.path.join(out, 'backbones.jsonl'), 'w') as f:
    for length, sample, path in backbones:
        entry = parse_PDB(path)[0]
        entry['name'] = f'length_{length}_{sample}'
        f.write(json.dumps(entry) + '\n')

subprocess.run([sys.executable, os.path.join(MPNN, 'protein_mpnn_run.py'),
                '--jsonl_path', os.path.join(out, 'backbones.jsonl'), '--out_folder', os.path.join(out, 'mpnn'),
                '--num_seq_per_target', '8', '--batch_size', '8', '--sampling_temp', '0.1', '--seed', '38',
                '--backbone_noise', '0.0', '--model_name', 'v_48_020',
                '--path_to_model_weights', os.path.join(MPNN, 'vanilla_model_weights'), '--suppress_print', '1'],
               check=True)

rows = []
for length, sample, _ in backbones:
    k = 0
    for line in open(os.path.join(out, 'mpnn', 'seqs', f'length_{length}_{sample}.fa')):
        if line.startswith('>'):
            is_design = 'sample=' in line
        elif is_design:
            rows.append({'backbone': f'length_{length}/{sample}', 'k': k, 'sequence': line.strip()})
            k += 1
    assert k == 8, f'length_{length}/{sample} got {k} sequences'
pd.DataFrame(rows).to_csv(os.path.join(out, 'designs.csv'), index=False)