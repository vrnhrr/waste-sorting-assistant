"""Quantize the ONNX model to int8 with ONNX Runtime. Owner: Darya.

Static quantization (works for conv layers), calibrated on validation images.

Usage:
    python src/quantize.py --model models/model.onnx --out models/model_int8.onnx
"""

import argparse
import os
import random

from onnxruntime.quantization import (
    CalibrationDataReader,
    QuantFormat,
    QuantType,
    quantize_static,
)
from onnxruntime.quantization.shape_inference import quant_pre_process

from config import SEED
from data_utils import load_image, load_split


class ValReader(CalibrationDataReader):
    def __init__(self, paths, input_name):
        self.paths = iter(paths)
        self.input_name = input_name

    def get_next(self):
        path = next(self.paths, None)
        if path is None:
            return None
        return {self.input_name: load_image(path)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="models/model.onnx")
    parser.add_argument("--out", default="models/model_int8.onnx")
    parser.add_argument("--num-calib", type=int, default=100)
    args = parser.parse_args()

    paths = [p for p, _ in load_split("val")]
    random.seed(SEED)
    random.shuffle(paths)
    paths = paths[: args.num_calib]

    prepared = args.model.replace(".onnx", "_prep.onnx")
    quant_pre_process(args.model, prepared)

    quantize_static(
        prepared,
        args.out,
        ValReader(paths, "image"),
        quant_format=QuantFormat.QDQ,
        per_channel=True,
        activation_type=QuantType.QUInt8,
        weight_type=QuantType.QInt8,
    )
    os.remove(prepared)
    print(f"Saved {args.out} (calibrated on {len(paths)} validation images)")


if __name__ == "__main__":
    main()
