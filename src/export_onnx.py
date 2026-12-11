"""Export a trained PyTorch checkpoint to ONNX. Owner: Darya.

Usage:
    python src/export_onnx.py --checkpoint checkpoints/final.pt --out models/model.onnx
"""

import argparse

import torch

from config import IMG_SIZE
from models import build_model


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--checkpoint", required=True)
    parser.add_argument("--out", default="models/model.onnx")
    args = parser.parse_args()

    ckpt = torch.load(args.checkpoint, map_location="cpu")
    model = build_model(ckpt["arch"], ckpt["num_classes"])
    model.load_state_dict(ckpt["state_dict"])
    model.eval()

    dummy = torch.randn(1, 3, IMG_SIZE, IMG_SIZE)
    torch.onnx.export(
        model,
        dummy,
        args.out,
        input_names=["image"],
        output_names=["logits"],
        dynamic_axes={"image": {0: "batch"}, "logits": {0: "batch"}},
        opset_version=17,
        dynamo=False,  # older exporter: gives one self-contained .onnx file
    )
    print(f"Saved {args.out}")


if __name__ == "__main__":
    main()
