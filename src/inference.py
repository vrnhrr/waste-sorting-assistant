"""Running an ONNX model on CPU. Used by the app, threshold and comparison scripts."""

import numpy as np
import onnxruntime as ort


def load_session(model_path):
    return ort.InferenceSession(str(model_path), providers=["CPUExecutionProvider"])


def softmax(logits):
    e = np.exp(logits - logits.max(axis=1, keepdims=True))
    return e / e.sum(axis=1, keepdims=True)


def predict_probs(session, x):
    """x: preprocessed array (N, 3, H, W). Returns class probabilities (N, num_classes)."""
    input_name = session.get_inputs()[0].name
    logits = session.run(None, {input_name: x})[0]
    return softmax(logits)
