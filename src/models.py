"""Model definitions. Owner: Kevser.

Contract used by export_onnx.py (Darya):
- build_model(arch, num_classes) returns a torch.nn.Module that outputs raw logits.
- Training saves checkpoints with
      torch.save({"arch": arch, "num_classes": num_classes, "state_dict": model.state_dict()},
                 "checkpoints/<name>.pt")
- Inputs are preprocessed as in src/data_utils.py (IMG_SIZE, MEAN, STD from src/config.py).
"""


def build_model(arch, num_classes):
    # TODO (Kevser): small CNN baseline and the pretrained backbone.
    raise NotImplementedError(f"Model '{arch}' is not defined yet")
