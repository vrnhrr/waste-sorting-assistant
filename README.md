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
src/            all code
```

## Install

Python 3.10 or newer. No GPU needed.

```
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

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

TODO: disclose any AI coding assistant use here.
