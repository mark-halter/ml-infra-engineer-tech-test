# Concept Drift Tracking & Alerting — Scaffold

This scaffold is for a take‑home assignment: **Design a system to track concept drift and alert when it is detected.**

## What’s included
- **Detectors:** Population Stability Index (PSI) and Kolmogorov–Smirnov (KS) two‑sample test (pure NumPy implementation).
- **Streaming simulator:** Batches an input CSV to simulate an incoming data stream.
- **Config & thresholds:** YAML config to choose features, detectors, and alert thresholds.
- **Alerting:** Pluggable alert interface; sample prints to stdout (extend for Slack/Email/PagerDuty).
- **CLI runner:** One command to run monitoring against a reference dataset and a stream.

## Quick start

```bash
# (Optional) Create and activate a virtualenv
python -m venv .venv && source .venv/bin/activate

# Install deps
pip install -r requirements.txt

# Try the simulator to generate a toy stream
python scripts/simulate_stream.py --out data/stream.csv --rows 2000 --drift_at 1200

# Run the monitor (adjust feature list & thresholds in config/default.yaml)
python -m drift_monitor.runner   --config config/default.yaml   --reference data/reference.csv   --stream data/stream.csv
```

## Expected data format
CSV with header. For example:
```
f_num1,f_num2,label
0.12,3.4,0
...
```

Place a **reference** CSV at `data/reference.csv` (training distribution) and a **stream** CSV at `data/stream.csv` (live stream or simulator output).

## How it works
1. The runner loads config and the reference dataset.
2. It iterates the stream in batches, computing detector statistics for each selected feature.
3. If any statistic passes its alert threshold (e.g., PSI ≥ 0.25 or KS p‑value ≤ 0.01), an alert is emitted.
4. Metrics are logged to stdout (extend to Prometheus/OpenTelemetry as a follow‑up).

## Extend it
- Add new detectors: create a file in `src/drift_monitor/detectors/` and register it in `runner.py`.
- Add alerting sinks: implement `AlertSink` and wire it in `runner.py`.
- Persist metrics: write JSONL/Parquet under a `metrics/` folder or push to a TSDB.
- Add dashboards: generate a small HTML or Grafana dashboard.
- Add ground‑truth monitoring: if labels arrive later, include performance drift metrics.

## Tests
Run basic unit tests:
```bash
pytest -q
```

Good luck!
