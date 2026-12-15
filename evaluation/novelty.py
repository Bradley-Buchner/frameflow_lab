"""Measures how novel the designable backbones are with FoldSeek.

Each designable backbone (scRMSD < 2) is uploaded to search.foldseek.com and searched
against the PDB. Novelty is measured as the highest TM-score among the hits (and is
called 'pdbTM'). TM-score is given as a number out of 100, normalized by the length of
the backbone. Consequentially, backbones with no hit in the PDB are left out of the mean
computation, which artificially raises it a bit.

The FrameFlow paper only says that FoldSeek was used, so the FoldSeek configuration
reflects choices I made.
"""
import os
import sys
import time

import pandas as pd
import requests

URL = 'https://search.foldseek.com/api'
samples, out = sys.argv[1:]
table = pd.read_csv(os.path.join(out, 'backbones.csv'))
names = list(table[table.sc_rmsd < 2].backbone)
path = os.path.join(out, 'novelty.csv')
found = pd.read_csv(path, index_col='backbone').pdb_tm.to_dict() if os.path.exists(path) else {}


def best_tm(pdb):
    while True:
        with open(pdb, 'rb') as f:
            r = requests.post(f'{URL}/ticket', files={'q': f}, data={'mode': 'tmalign', 'database[]': 'pdb100'})
        if r.status_code != 429:
            break
        print('rate limited, waiting a minute')
        time.sleep(60)
    r.raise_for_status()
    ticket = r.json()
    while ticket['status'] not in ('COMPLETE', 'ERROR'):
        time.sleep(5)
        ticket = requests.get(f"{URL}/ticket/{ticket['id']}").json()
    if ticket['status'] == 'ERROR':
        sys.exit(f'FoldSeek failed on {pdb}')
    result = requests.get(f"{URL}/result/{ticket['id']}/0").json()
    hits = result['results'][0]['alignments'] or []
    return max((a['score'] / 100 for group in hits for a in group), default=float('nan'))


for name in names:
    if name not in found:
        found[name] = best_tm(os.path.join(samples, name, 'sample.pdb'))
        pd.Series(found, name='pdb_tm').rename_axis('backbone').to_csv(path)
        print(name, found[name])
        time.sleep(10)

tms = pd.Series([found[n] for n in names], dtype=float)
print(f'{len(names)} designable backbones, {tms.isna().sum()} without a hit')
print(f'mean pdbTM {tms.mean():.3f}, median {tms.median():.3f}')