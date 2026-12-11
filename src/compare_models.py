"""Compare the original and quantized ONNX models: file size, CPU latency, test accuracy
and macro-F1. Owner: Darya.

Uses the test set, so run it once, at the end, after the final model is chosen.

Usage:
    python src/compare_models.py --fp32 models/model.onnx --int8 models/model_int8.onnx
"""

import argparse
import os
import time

import numpy as np
from sklearn.metrics import accuracy_score, f1_score

from config import RESULTS_DIR
from data_utils import load_image, load_split
from inference import load_session, predict_probs

NUM_LATENCY_IMAGES = 50


def evaluate(model_path, images, labels):
    session = load_session(model_path)

    # Warm-up, then time one image at a time.
    predict_probs(session, images[0])
    times = []
    for x in images[:NUM_LATENCY_IMAGES]:
        start = time.perf_counter()
        predict_probs(session, x)
        times.append((time.perf_counter() - start) * 1000)

    preds = np.array([predict_probs(session, x).argmax() for x in images])
    return {
        "size_mb": os.path.getsize(model_path) / 1e6,
        "latency_ms": float(np.median(times)),
        "accuracy": accuracy_score(labels, preds),
        "macro_f1": f1_score(labels, preds, average="macro"),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--fp32", default="models/model.onnx")
    parser.add_argument("--int8", default="models/model_int8.onnx")
    args = parser.parse_args()

    items = load_split("test")
    if len(items) < NUM_LATENCY_IMAGES:
        print(f"Warning: only {len(items)} test images, latency needs at least {NUM_LATENCY_IMAGES}")
    images = [load_image(p) for p, _ in items]
    labels = np.array([y for _, y in items])

    lines = [
        "| Model | Size (MB) | Median CPU latency (ms/image) | Test accuracy | Test macro-F1 |",
        "| --- | --- | --- | --- | --- |",
    ]
    for name, path in [("Original (fp32)", args.fp32), ("Quantized (int8)", args.int8)]:
        r = evaluate(path, images, labels)
        lines.append(
            f"| {name} | {r['size_mb']:.2f} | {r['latency_ms']:.1f} | {r['accuracy']:.3f} | {r['macro_f1']:.3f} |"
        )

    table = "\n".join(lines)
    print(table)
    RESULTS_DIR.mkdir(exist_ok=True)
    out = RESULTS_DIR / "quantization_table.md"
    out.write_text(table + "\n")
    print(f"Saved {out}")


if __name__ == "__main__":
    main()
