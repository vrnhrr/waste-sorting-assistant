"""Shared settings. Everyone imports from here so preprocessing is identical
in training, evaluation, export and the app."""

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Set WASTE_DATA_DIR to use a data folder outside the repo (e.g. on Google Drive).
DATA_DIR = Path(os.environ.get("WASTE_DATA_DIR", str(ROOT / "data")))
IMAGES_DIR = DATA_DIR / "images"
STRESS_DIR = DATA_DIR / "stress"
# Class list is kept in the repo so the app runs without the private dataset.
CLASSES_FILE = ROOT / "data" / "classes.txt"
METADATA_FILE = DATA_DIR / "metadata.csv"
SPLITS_FILE = DATA_DIR / "splits.csv"

CHECKPOINTS_DIR = ROOT / "checkpoints"
MODELS_DIR = ROOT / "models"
RESULTS_DIR = ROOT / "results"

SEED = 42

# Input size and normalization (ImageNet values, used by pretrained backbones).
IMG_SIZE = 224
MEAN = [0.485, 0.456, 0.406]
STD = [0.229, 0.224, 0.225]
