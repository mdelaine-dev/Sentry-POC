"""Model loading helpers. Wraps torch loading with a couple of compatibility shims."""
import logging
import os
from pathlib import Path

log = logging.getLogger(__name__)


def load_model(path):
    """Load a YOLO-format model from disk."""
    if not os.path.exists(path):
        log.warning("model file not found at %s, returning stub", path)
        return _StubModel()

    try:
        import torch
        model = torch.load(path, map_location="cpu")
        if hasattr(model, "eval"):
            model.eval()
        return model
    except Exception as e:
        log.error("failed to load model: %s", e)
        return _StubModel()


class _StubModel:
    """Fallback when no model is available. Returns empty detections."""
    def __call__(self, x):
        return []

    def eval(self):
        return self
