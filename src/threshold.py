"""Coverage vs accuracy for several confidence thresholds, on validation data. Owner: Darya.

Coverage = share of photos the app answers (top confidence >= threshold).
Accuracy = accuracy on the answered photos only.

Usage:
    python src/threshold.py --model models/model.onnx
"""

import argparse
import csv

import numpy as np

from config import RESULTS_DIR
from data_utils import load_image, load_split
from inference import load_session, predict_probs

THRESHOLDS = [0.0, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="models/model.onnx")
    args = parser.parse_args()

    session = load_session(args.model)
    items = load_split("val")
    probs = np.concatenate([predict_probs(session, load_image(p)) for p, _ in items])
    labels = np.array([y for _, y in items])

    confidence = probs.max(axis=1)
    correct = probs.argmax(axis=1) == labels

    rows = []
    for t in THRESHOLDS:
        answered = confidence >= t
        coverage = answered.mean()
        accuracy = correct[answered].mean() if answered.any() else float("nan")
        rows.append((t, coverage, accuracy, int(answered.sum())))

    RESULTS_DIR.mkdir(exist_ok=True)
    out = RESULTS_DIR / "threshold_table.csv"
    with open(out, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["threshold", "coverage", "accuracy_answered", "n_answered"])
        for t, cov, acc, n in rows:
            writer.writerow([t, f"{cov:.3f}", f"{acc:.3f}", n])

    print(f"Validation images: {len(items)}")
    print("threshold | coverage | accuracy on answered")
    for t, cov, acc, n in rows:
        print(f"{t:9.2f} | {cov:8.3f} | {acc:.3f}")
    print(f"Saved {out}")


if __name__ == "__main__":
    main()
