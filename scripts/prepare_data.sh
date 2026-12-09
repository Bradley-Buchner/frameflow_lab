#!/bin/sh
# Prepares the CATH domains for training. Output goes to data/work/processed/.
# Run scripts/setup_env.sh first.
set -eu
cd "$(dirname "$0")/.."

(cd data && shasum -a 256 -c cath_s40_mini.tar.gz.sha256)

# process_pdb_files.py deletes the files it reads so we give it an unpacked copy
rm -rf data/work/raw_pdbs data/work/processed
mkdir -p data/work/raw_pdbs
tar -xzf data/cath_s40_mini.tar.gz --strip-components=2 -C data/work/raw_pdbs

cd frameflow
PYTHONPATH=. ../.venv/bin/python data/process_pdb_files.py --num_processes 4 \
    --pdb_dir ../data/work/raw_pdbs --write_dir ../data/work/processed
cd ..

# Training needs an oligomeric_detail column.
# Row order matters because it decides which proteins are held out, so use the order in
# the manifest.
.venv/bin/python - <<'PY'
import pandas as pd

path = 'data/work/processed/metadata.csv'
order = pd.read_csv('data/cath_s40_mini/manifest.csv').chain_id
table = pd.read_csv(path, index_col='pdb_name').loc[order].rename_axis('pdb_name')
table['oligomeric_detail'] = 'monomeric'
table.to_csv(path)
PY