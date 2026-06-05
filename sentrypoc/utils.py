"""Small utilities — letterbox resize, IO helpers, time formatting."""
import time
from typing import Tuple

import numpy as np


def letterbox(img: np.ndarray, new_shape: Tuple[int, int], color=(114, 114, 114)) -> np.ndarray:
    """Resize and pad image while preserving aspect ratio."""
    try:
        import cv2
    except ImportError:
        return img

    shape = img.shape[:2]
    if isinstance(new_shape, int):
        new_shape = (new_shape, new_shape)

    r = min(new_shape[0] / shape[0], new_shape[1] / shape[1])
    new_unpad = (int(round(shape[1] * r)), int(round(shape[0] * r)))
    dw, dh = new_shape[1] - new_unpad[0], new_shape[0] - new_unpad[1]
    dw, dh = dw / 2, dh / 2

    if shape[::-1] != new_unpad:
        img = cv2.resize(img, new_unpad, interpolation=cv2.INTER_LINEAR)

    top, bottom = int(round(dh - 0.1)), int(round(dh + 0.1))
    left, right = int(round(dw - 0.1)), int(round(dw + 0.1))
    img = cv2.copyMakeBorder(img, top, bottom, left, right, cv2.BORDER_CONSTANT, value=color)
    return img


def ts_ms() -> int:
    """Current timestamp in milliseconds."""
    return int(time.time() * 1000)
