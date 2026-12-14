"""Completes the self-consistency loop and scores designability (how close the folds
of the designed sequences are to the sampled backbones).

scRMSD is computed as the lowest CA RMSD between a backbone and the folds of its
8 sequences. Below 2 A counts as designable, as in the FrameFlow paper.

scTM is computed as the highest TM-score over the same folds.
"""
import os
import sys

import numpy as np
import pandas as pd
from tmtools import tm_align

samples, out = sys.argv[1:]


def ca_coords(path):
    xyz = []
    for line in open(path):
        if line.startswith('ENDMDL'):
            break
        if line.startswith('ATOM') and line[12:16].strip() == 'CA' and line[16] in ' A':
            xyz.append((float(line[30:38]), float(line[38:46]), float(line[46:54])))
    return np.array(xyz)


def rmsd(a, b):
    a, b = a - a.mean(0), b - b.mean(0)
    u, s, vt = np.linalg.svd(a.T @ b)
    s[-1] *= np.sign(np.linalg.det(u @ vt))
    return float(np.sqrt(max((a ** 2).sum() + (b ** 2).sum() - 2 * s.sum(), 0) / len(a)))


rows = []
for name in pd.read_csv(os.path.join(out, 'designs.csv')).backbone.unique():
    backbone = ca_coords(os.path.join(samples, name, 'sample.pdb'))
    rmsds, tms = [], []
    for k in range(8):
        fold = ca_coords(os.path.join(out, 'folded', name, f'seq_{k}.pdb'))
        rmsds.append(rmsd(fold, backbone))
        tms.append(tm_align(fold, backbone, 'A' * len(fold), 'A' * len(backbone)).tm_norm_chain1)
    rows.append({'backbone': name, 'length': len(backbone), 'sc_rmsd': min(rmsds), 'sc_tm': max(tms)})
table = pd.DataFrame(rows)
table.to_csv(os.path.join(out, 'backbones.csv'), index=False)

summary = []
for label, g in list(table.groupby('length')) + [('all', table)]:
    summary.append({'length': label, 'backbones': len(g), 'designable': int((g.sc_rmsd < 2).sum()),
                    'median scRMSD': g.sc_rmsd.median(), 'median scTM': g.sc_tm.median()})
print(pd.DataFrame(summary).round(3).to_string(index=False))