#!/usr/bin/env python3
"""
Run plate detection over a video source and post events to the ingest endpoint.

Originally written to consume the RTSP feed from the QA test camera; now
works against any cv2-readable source (file, RTSP, webcam).
"""
import argparse
import logging
import time

from sentrypoc.config import FRAME_STRIDE, LOG_FORMAT, LOG_LEVEL
from sentrypoc.detect import PlateDetector
from sentrypoc.ingest import post_event, archive_to_s3
from sentrypoc.utils import ts_ms


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", required=True, help="video file, RTSP URL, or camera index")
    ap.add_argument("--camera-id", default="cam-001")
    ap.add_argument("--archive", action="store_true", help="also archive events to S3")
    ap.add_argument("--no-post", action="store_true", help="skip POST to ingest")
    args = ap.parse_args()

    logging.basicConfig(level=LOG_LEVEL, format=LOG_FORMAT)
    log = logging.getLogger("sentry")

    try:
        import cv2
    except ImportError:
        log.error("opencv not installed")
        return 1

    src = int(args.source) if args.source.isdigit() else args.source
    cap = cv2.VideoCapture(src)
    if not cap.isOpened():
        log.error("could not open source: %s", args.source)
        return 1

    detector = PlateDetector()
    frame_idx = 0
    batch = []

    log.info("starting detection loop")
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            if frame_idx % FRAME_STRIDE != 0:
                frame_idx += 1
                continue

            detections = detector.detect(frame)
            if detections:
                event = {
                    "camera_id": args.camera_id,
                    "ts_ms": ts_ms(),
                    "detections": [
                        {
                            "bbox": d.bbox,
                            "confidence": d.confidence,
                            "class_id": d.class_id,
                            "plate_text": d.plate_text,
                        }
                        for d in detections
                    ],
                }
                if not args.no_post:
                    post_event(event)
                batch.extend(detections)

            frame_idx += 1
    finally:
        cap.release()

    if args.archive and batch:
        archive_to_s3(batch, args.camera_id, ts_ms())

    log.info("processed %d frames, %d detections", frame_idx, len(batch))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
