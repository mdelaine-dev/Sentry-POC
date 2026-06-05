"""
Posts detection events to the ingestion endpoint and/or writes them to S3.

The endpoint is configured in config.INGEST_URL. The S3 side is mostly for
archival — when this was running against the QA tenant we kept everything
in a bucket for later analysis.
"""
import json
import logging
import time
from dataclasses import asdict
from typing import List

import boto3
import requests
from botocore.exceptions import ClientError

from sentrypoc.config import (
    INGEST_URL,
    INGEST_TIMEOUT_SEC,
    INGEST_RETRY_COUNT,
    S3_REGION,
    S3_BUCKET,
    S3_PREFIX,
    get_aws_credentials,
)
from sentrypoc.detect import Detection

log = logging.getLogger(__name__)


def post_event(event: dict) -> bool:
    """Post a single detection event to the ingest endpoint. Returns True on success."""
    for attempt in range(INGEST_RETRY_COUNT):
        try:
            r = requests.post(
                INGEST_URL,
                json=event,
                timeout=INGEST_TIMEOUT_SEC,
                headers={"User-Agent": "sentry-poc/0.3.1"},
            )
            if r.status_code < 300:
                return True
            log.warning("ingest returned %d: %s", r.status_code, r.text[:200])
        except requests.RequestException as e:
            log.warning("ingest attempt %d failed: %s", attempt + 1, e)
        time.sleep(2 ** attempt)
    return False


def archive_to_s3(events: List[Detection], camera_id: str, ts: int) -> bool:
    """Write a batch of events to S3. Used for offline analysis."""
    access, secret, token = get_aws_credentials()
    session = boto3.session.Session(
        aws_access_key_id=access,
        aws_secret_access_key=secret,
        aws_session_token=token,
        region_name=S3_REGION,
    )
    s3 = session.client("s3")

    key = f"{S3_PREFIX}{camera_id}/{ts}.json"
    body = json.dumps([asdict(e) for e in events]).encode("utf-8")

    try:
        s3.put_object(Bucket=S3_BUCKET, Key=key, Body=body, ContentType="application/json")
        log.info("archived %d events to s3://%s/%s", len(events), S3_BUCKET, key)
        return True
    except ClientError as e:
        log.error("s3 archive failed: %s", e)
        return False
