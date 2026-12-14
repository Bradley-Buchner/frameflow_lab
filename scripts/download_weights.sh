#!/bin/sh
# Downloads the model weights into frameflow/weights/.
# Run setup_env.sh before running this.
set -eu
cd "$(dirname "$0")/../frameflow"
mkdir -p weights

# published FrameFlow checkpoints
if [ ! -d weights/pdb ]; then
    curl -fL -o weights/weights.tar.gz https://zenodo.org/records/12776473/files/weights.tar.gz
    tar -xzf weights/weights.tar.gz
    rm weights/weights.tar.gz
fi

# ProteinMPNN
if [ ! -d weights/proteinmpnn ]; then
    git clone https://github.com/dauparas/ProteinMPNN weights/proteinmpnn
    git -C weights/proteinmpnn checkout -q 8907e6671bfbfc92303b5f79c4b5e6ce47cdef57
fi

# ESMFold v1
../.venv-fold/bin/hf download biohub/esmfold_v1 \
    --revision 75a3841ee059df2bf4d56688166c8fb459ddd97a \
    --local-dir weights/esmfold/esmfold_v1

shasum -a 256 -c ../scripts/weights.sha256