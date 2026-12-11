"""Gradio web app running the ONNX model on CPU. Owner: Darya.

Usage:
    python app/app.py
Then open http://127.0.0.1:7860

Settings (model file, threshold, reject class) are in app/app_config.json.
"""

import json
import sys
from pathlib import Path

import gradio as gr

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from data_utils import load_classes, preprocess  # noqa: E402
from inference import load_session, predict_probs  # noqa: E402

config = json.loads((Path(__file__).parent / "app_config.json").read_text())
MODEL_PATH = ROOT / config["model_path"]
THRESHOLD = config["threshold"]
REJECT_CLASS = config["reject_class"]

CLASSES = load_classes()
session = load_session(MODEL_PATH)

NOTE = (
    "Take a photo of a single waste item and upload it. The app suggests which bin it goes in. "
    "It is a student project trained on a small set of our own photos, so it can be wrong. "
    "If unsure, check the local sorting rules."
)


def classify(image):
    if image is None:
        return {}, "Upload a photo first."

    probs = predict_probs(session, preprocess(image))[0]
    top3 = probs.argsort()[::-1][:3]
    scores = {CLASSES[i]: float(probs[i]) for i in top3}

    best = CLASSES[top3[0]]
    confidence = probs[top3[0]]
    if confidence < THRESHOLD:
        answer = f"Unsure (confidence {confidence:.0%} is below {THRESHOLD:.0%}). Try another photo."
    elif best == REJECT_CLASS:
        answer = "This does not look like a waste item the app can sort."
    else:
        answer = f"Put it in: {best} ({confidence:.0%})"
    return scores, answer


demo = gr.Interface(
    fn=classify,
    inputs=gr.Image(type="pil", label="Photo"),
    outputs=[gr.Label(num_top_classes=3, label="Top 3"), gr.Textbox(label="Answer")],
    title="Smart Waste-Sorting Assistant",
    description=NOTE,
    flagging_mode="never",
)

if __name__ == "__main__":
    demo.launch()
