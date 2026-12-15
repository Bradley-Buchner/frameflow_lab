"""Clusters sampled backbones with MaxCluster.

- Backbones are clustered at a TM-score of 0.5, matching the FrameFlow paper
- Chosen mode is single linkage is the chosen mode
- Diversity is defined as the number of clusters over all backbones divided by the
number of designable ones (scRMSD below 2 A), matching the FrameFlow paper
- Also derived are '# of clusters among designable backbones', and 'clusters per
designable backbone'.
"""
import os
import re
import subprocess
import sys

import pandas as pd

samples, out = [os.path.abspath(a) for a in sys.argv[1:]]
table = pd.read_csv(os.path.join(out, 'backbones.csv')).sort_values(['length', 'backbone'])


def count_clusters(names, tag):
    """Returns the number of clusters MaxCluster finds for a collection of backbones."""
    if len(names) < 2:
        return len(names)
    with open(os.path.join(out, f'{tag}.list'), 'w') as f:
        f.writelines(f'/samples/{name}/sample.pdb\n' for name in names)
    r = subprocess.run(['docker', 'run', '--rm', '--platform', 'linux/amd64',
                        '-v', f'{samples}:/samples:ro', '-v', f'{out}:/out', '-w', '/out', 'maxcluster',
                        '-l', f'/out/{tag}.list', '-C', '1', '-in', '-T', '0.5', '-Tm', '0.5', '-noalign'],
                       capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr)
    text = r.stdout + r.stderr
    with open(os.path.join(out, f'{tag}.log'), 'w') as f:
        f.write(text)
    found = re.search(r'(\d+) Clusters @ Threshold', text)
    if not found:
        sys.exit(f'no cluster count in {tag}.log')
    return int(found.group(1))


designable = table[table.sc_rmsd < 2]
k = len(designable)
n_all = count_clusters(list(table.backbone), 'all')
n_des = count_clusters(list(designable.backbone), 'designable')
row = {'backbones': len(table), 'designable': k, 'clusters_all': n_all,
       'clusters_per_designable': n_all / k if k else float('nan'),
       'clusters_among_designable': n_des,
       'among_designable_per_designable': n_des / k if k else float('nan')}
pd.DataFrame([row]).round(3).to_csv(os.path.join(out, 'diversity.csv'), index=False)
for key, value in row.items():
    print(key, round(value, 3))