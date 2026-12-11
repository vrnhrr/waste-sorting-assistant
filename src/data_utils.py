"""Reading the class list, the split file and images."""

import csv

import numpy as np
from PIL import Image, ImageOps

from config import CLASSES_FILE, SPLITS_FILE, IMAGES_DIR, IMG_SIZE, MEAN, STD


def load_classes():
    """Class names in index order, one per line in data/classes.txt."""
    lines = CLASSES_FILE.read_text(encoding="utf-8").splitlines()
    classes = [line.strip() for line in lines if line.strip() and not line.startswith("#")]
    if not classes:
        raise ValueError(f"No classes found in {CLASSES_FILE}")
    return classes


def load_split(split_name):
    """Returns a list of (image_path, label_index) for 'train', 'val' or 'test'."""
    classes = load_classes()
    items = []
    with open(SPLITS_FILE, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["split"] == split_name:
                items.append((IMAGES_DIR / row["filename"], classes.index(row["label"])))
    return items


def preprocess(image):
    """PIL image -> float32 array of shape (1, 3, IMG_SIZE, IMG_SIZE), normalized.

    Same steps as the eval transform in training:
    fix phone rotation, RGB, resize, scale to [0, 1], normalize.
    """
    image = ImageOps.exif_transpose(image).convert("RGB")
    image = image.resize((IMG_SIZE, IMG_SIZE), Image.BILINEAR)
    x = np.asarray(image, dtype=np.float32) / 255.0
    x = (x - np.array(MEAN, dtype=np.float32)) / np.array(STD, dtype=np.float32)
    x = x.transpose(2, 0, 1)[np.newaxis, :]
    return x.astype(np.float32)


def load_image(path):
    with Image.open(path) as image:
        return preprocess(image)
