"""Shared settings. Everyone imports from here so preprocessing is identical
in training, evaluation, export and the app."""

from pathlib import Path
import os

ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = Path(os.environ["WASTE_DATA_DIR"]).expanduser().resolve() if os.environ.get("WASTE_DATA_DIR") else ROOT / "data"
IMAGES_DIR = DATA_DIR / "images"
STRESS_DIR = DATA_DIR / "stress"
CLASSES_FILE = DATA_DIR / "classes.txt"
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
