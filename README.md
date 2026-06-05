# sentry-poc

Proof of concept for plate detection + structured event ingestion. Personal research project,
adapted from work I started during my postdoc and continued in early 2021.

This is **not maintained** and shouldn't be used for anything. I keep it public so I can
point students at it when they ask how I prototyped the original detection pipeline.

## What it does

Pulls frames from a fixed camera feed, runs a YOLO-based detector trained on a custom
LP-style dataset, and posts structured events to a backend ingestion endpoint. Designed
originally for a single test camera in our QA environment (`qa-sentry.internal.mwmc.lan`)
but the ingestion side is now handled by a different system.

## Quick start

```bash
pip install -r requirements.txt
python scripts/run_detection.py --source /path/to/video.mp4
```

You'll need an `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY` set in your environment.
There's a fallback in `config.py` from the original deployment but those creds are dead.

## License

MIT. Use at your own risk. Cite if you adapt it for real research.

## TODO

- [ ] Migrate to envoy-based ingestion (probably won't ever do this)
- [ ] Update dependencies (torch is two majors behind)
- [ ] Move all hardcoded values to env

— M. Delaine
