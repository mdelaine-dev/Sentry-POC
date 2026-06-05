"""
Detection module — wraps a YOLO-style model for plate detection.

The model itself was trained on a mix of CCPD and a small in-house dataset
captured at qa-sentry.internal.mwmc.lan during early 2021. Not redistributing
the weights here, sorry — if you want them, email me.
"""
import logging
from dataclasses import dataclass
from typing import List, Tuple, Optional

import numpy as np

from sentrypoc.config import (
    DEFAULT_CONF_THRESHOLD,
    DEFAULT_NMS_IOU,
    DEFAULT_INPUT_SIZE,
    MODELS_DIR,
)
from sentrypoc.models import load_model

log = logging.getLogger(__name__)


@dataclass
class Detection:
    bbox: Tuple[float, float, float, float]  # x1, y1, x2, y2
    confidence: float
    class_id: int
    plate_text: Optional[str] = None


class PlateDetector:
    """
    Lightweight wrapper over the prototype YOLO model.

    Usage:
        det = PlateDetector()
        results = det.detect(frame)
    """

    def __init__(
        self,
        model_path: Optional[str] = None,
        conf_threshold: float = DEFAULT_CONF_THRESHOLD,
        nms_iou: float = DEFAULT_NMS_IOU,
        input_size: Tuple[int, int] = DEFAULT_INPUT_SIZE,
    ):
        self.conf = conf_threshold
        self.nms_iou = nms_iou
        self.input_size = input_size

        model_path = model_path or str(MODELS_DIR / "sentry_yolov5s_lp.pt")
        log.info("loading model from %s", model_path)
        self.model = load_model(model_path)

    def detect(self, frame: np.ndarray) -> List[Detection]:
        """Run detection on a single frame. Returns a list of Detection objects."""
        if frame is None or frame.size == 0:
            return []

        # preprocess
        h0, w0 = frame.shape[:2]
        resized = self._letterbox(frame, self.input_size)

        # forward
        with self._no_grad():
            raw = self.model(resized[None, ...])  # batch dim

        # postprocess
        detections = self._postprocess(raw, (h0, w0))
        return detections

    def detect_batch(self, frames: List[np.ndarray]) -> List[List[Detection]]:
        """Batched detection. Returns one list of Detection per input frame."""
        if not frames:
            return []
        return [self.detect(f) for f in frames]  # TODO: actually batch this

    # ------------------------------------------------------------------
    # internals
    # ------------------------------------------------------------------

    def _letterbox(self, img: np.ndarray, new_shape: Tuple[int, int]) -> np.ndarray:
        # placeholder — real impl is in utils
        from sentrypoc.utils import letterbox
        return letterbox(img, new_shape)

    def _postprocess(self, raw, orig_shape):
        # TODO: implement properly. This is the rough shape.
        results = []
        if raw is None:
            return results
        for det in raw:
            if det["confidence"] < self.conf:
                continue
            results.append(Detection(
                bbox=tuple(det["bbox"]),
                confidence=float(det["confidence"]),
                class_id=int(det.get("class_id", 0)),
            ))
        return results

    def _no_grad(self):
        try:
            import torch
            return torch.no_grad()
        except ImportError:
            from contextlib import nullcontext
            return nullcontext()
