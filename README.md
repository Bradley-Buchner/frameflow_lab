# FrameFlow-Lab

An exploration into machine learning for computational protein design.

This project trains a small version of FrameFlow (Yim et al., 2023)–a published model that generates protein backbones via SE(3) flow matching–on a laptop in a data- and compute-scarce setting, compares it to the published version, and modifies it to explore recent contributions to the field of computational protein design.

## Abstract
Since the release of ProteinMPNN and RFdiffusion in 2022 and 2023, the field of computational protein design has grown rapidly. Where earlier models focused mostly on generating backbones, newer models can now design all-atom structures, functional active sites and a much larger range of biomolecular interactions. Critically, much of this growth has relied on improvements to GPUs and the buildout of large-scale compute, leaving many models and their evaluations hard to reproduce without at least similar access. This accessibility problem is slowly fading, however, thanks to improvements in small-scale compute and software. But, an important question remains: without access to large-scale compute, what research in computational protein design can you really do? Guided by that question, this project set out with two goals: (1) train and evaluate a capable protein backbone generator from scratch at “laptop scale” using SE(3) flow matching via FrameFlow, and (2) use that same model to explore and reproduce other contributions to the field, starting with Proteina-style fold-class conditioning. The resulting model, albeit much weaker than the published version of FrameFlow, a consequence of being trained on fewer data, less diverse data, and for less time, generated designable backbones at a meaningful rate of 36%. Published FrameFlow generates designable backbones at a rate of 92%. With respect to the second goal, work toward it is currently under way. 

Beyond the accessibility question, this study demonstrates how applying a new idea to a model that is cheap to retrain lets us trace its consequences potentially farther than what was published and build intuition for cause and effect. It also lets us test whether a method’s gain is reproducible at laptop scale, which points not only to how easily other researchers can understand it, verify it, and improve upon it, but also to whether it has properties that make it well-aligned to the structure of the learning task. Together, these results suggest that meaningful protein design research is still possible without large-scale compute. 

## Usage

For a notebook-style walkthrough of results, see `baseline/explore.ipynb`.

Run these from the repository root (needs an Apple Silicon Mac with Python 3.11).

Setting up the environments and downloading the weights:

```sh
sh scripts/setup_env.sh
sh scripts/download_weights.sh
```

Sampling one 70-residue backbone from the published weights version of FrameFlow, which writes a PDB file under `frameflow/inference_outputs/`:

```sh
cd frameflow
PYTHONPATH=. PYTORCH_ENABLE_MPS_FALLBACK=1 WANDB_MODE=disabled ../.venv/bin/python experiments/inference_se3_flows.py \
    'inference.samples.length_subset=[70]' inference.samples.samples_per_length=1
```

Training a small model from scratch. The arguments are a name, a seed, and a number of steps:

```sh
sh scripts/prepare_data.sh
sh scripts/train.sh my-model 123 24000
```

## Credits and licenses
This project is not affiliated with or endorsed by Microsoft or FrameFlow's authors. The code in `frameflow/` comes from [microsoft/protein-frame-flow](https://github.com/microsoft/protein-frame-flow) (licensed under [MIT](frameflow/LICENSE)), and includes code from [OpenFold](https://github.com/aqlaboratory/openfold) (licensed under [Apache 2.0](LICENSES/Apache-2.0.txt)). 

My code contributions are under [MIT license](LICENSE). My text, figures, and tables are under [CC BY 4.0](LICENSES/CC-BY-4.0.txt).


## References
- Yim et al. (2024). [Improved motif-scaffolding with SE(3) flow matching](https://openreview.net/forum?id=fa1ne8xDGn). Transactions on Machine Learning Research.
- Yim et al. (2023). [Fast protein backbone generation with SE(3) flow matching](https://arxiv.org/abs/2310.05297). arXiv:2310.05297.
- Dauparas et al. (2022). [Robust deep learning-based protein sequence design using ProteinMPNN](https://doi.org/10.1126/science.add2187). Science 378:49-56.
- Lin et al. (2023). [Evolutionary-scale prediction of atomic-level protein structure with a language model](https://doi.org/10.1126/science.ade2574). Science 379:1123-1130.