# Smart Waste-Sorting Assistant

Deep Learning (FMISB21502) final project, Vilnius Tech.
A web app that takes a photo of a waste item and recommends the right bin.

Team: Anika (data), Kevser (models and evaluation), Darya (threshold, deployment, documentation).

## Repository layout

```
app/            Gradio app and its settings (app_config.json)
checkpoints/    PyTorch checkpoints (not committed)
data/           classes, metadata, split, images, stress set (see data/README.md)
docs/           class definitions, photo protocol, model card, report
experiments/    experiment_log.csv: every training run
models/         ONNX models (original and quantized)
results/        tables and figures
scripts/        reproducible data construction and preparation
notebooks/      Colab dataset setup
src/            all code
```

## Install

Python 3.10 or newer. No GPU needed.

```
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Dataset access

See [data/README.md](data/README.md), [class definitions](docs/class_definitions.md) and [photo protocol](docs/photo_protocol.md). The public repository contains code and non-sensitive documentation; the frozen image dataset and detailed metadata/splits must be obtained through authorized private team storage. Existing tracked CSV files are header-only templates; keep personal data and actual manifests out of public commits. Do not publish shared student photographs without permission. The main frozen dataset is **Full (4,435 images; 4,155 train, 107 validation, 173 test)**. Compact (1,143 images) is an optional additional comparison only. Request access to Anika's restricted Drive folder and use the [dataset preparation notebook](notebooks/Prepare_Full_or_Compact_Colab.ipynb) or the commands in [data/README.md](data/README.md). Run setup in the same runtime as the modeling code, with `VARIANT = 'Full'` and `WASTE_DATA_DIR` set before importing the project config. Do not resplit. The 53-image supplementary stress collection remains separate; see the data README for instructor-approval and collection limitations.

## Train

All runs use fixed seeds (`SEED` in `src/config.py`, plus `--seed` per run).

```
TODO (Kevser): training commands for the baseline, transfer model and ablations
```

## Evaluate

```
TODO (Kevser): test-set evaluation, stress set, Grad-CAM
```

## Export, threshold and quantization

```
python src/export_onnx.py --checkpoint checkpoints/final.pt --out models/model.onnx
python src/threshold.py --model models/model.onnx
python src/quantize.py --model models/model.onnx --out models/model_int8.onnx
python src/compare_models.py --fp32 models/model.onnx --int8 models/model_int8.onnx
```

Then set the chosen model file and threshold in `app/app_config.json`.

## Run the app

```
python app/app.py
```

Open http://127.0.0.1:7860 in a browser.

## AI coding assistant use

Anika used ChatGPT and Codex to assist with planning and drafting dataset documentation, proposing image labels, and batch renaming and organization. AI assistance was also used for metadata recovery, duplicate grouping, fixed grouped splitting, construction of Full and Compact, data validation and setup scripts. Human label verification, final dataset validation and measured outcomes remain the team's responsibility. The team should update this disclosure with the actual completed assistance and any additional model/deployment work before submission.
