#!/bin/sh
# Builds two Python environments from the pinned package lists:
#   .venv --- for training, sampling and evaluation
#   .venv-fold --- for running ESMFold
# Needs Python 3.11. Versions were pinned on Apple Silicon.
set -eu
cd "$(dirname "$0")/.."

python3.11 -m venv .venv
.venv/bin/python -m pip install -r requirements-lab.txt

python3.11 -m venv .venv-fold
.venv-fold/bin/python -m pip install -r requirements-fold.txt