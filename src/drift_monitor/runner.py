from __future__ import annotations
import argparse
import json
from typing import Dict, Any, List
import pandas as pd

from .config import load_config, AppConfig
from .data import load_csv, stream_in_batches
from .detectors.psi import PSIDetector
from .detectors.ks import KSDetector
from .alerting.print_alert import PrintAlert

def build_detectors(cfg: AppConfig):
    dets = {}
    if cfg.detectors["psi"].enabled:
        psi_cfg = cfg.detectors["psi"]
        dets["psi"] = PSIDetector(nbins=psi_cfg.nbins, use_quantile_bins=psi_cfg.use_quantile_bins)
    if cfg.detectors["ks"].enabled:
        dets["ks"] = KSDetector()
    return dets

def check_alerts(feature: str, results: Dict[str, Any], cfg: AppConfig) -> List[Dict[str, Any]]:
    alerts = []
    if "psi" in results:
        psi_val = results["psi"]["psi"]
        thr = cfg.detectors["psi"].alert_threshold
        if pd.notna(psi_val) and psi_val >= thr:
            alerts.append({
                "type": "drift_alert",
                "detector": "psi",
                "feature": feature,
                "psi": psi_val,
                "threshold": thr,
                "severity": "moderate" if psi_val < 0.5 else "major",
            })
    if "ks" in results:
        p = results["ks"]["pvalue"]
        thr = cfg.detectors["ks"].pvalue_alert_threshold
        if pd.notna(p) and p <= thr:
            alerts.append({
                "type": "drift_alert",
                "detector": "ks",
                "feature": feature,
                "pvalue": p,
                "threshold": thr,
                "severity": "major" if p < thr/10 else "moderate",
            })
    return alerts

def main():
    parser = argparse.ArgumentParser(description="Concept drift tracker & alerter.")
    parser.add_argument("--config", required=True, help="Path to YAML config")
    parser.add_argument("--reference", required=True, help="Path to reference CSV")
    parser.add_argument("--stream", required=True, help="Path to stream CSV")
    args = parser.parse_args()

    cfg = load_config(args.config)
    ref_df = load_csv(args.reference)

    # Basic validation
    missing = [f for f in cfg.features if f not in ref_df.columns]
    if missing:
        raise SystemExit(f"Missing features in reference data: {missing}")

    detectors = build_detectors(cfg)
    alerter = PrintAlert()

    # Prepare reference columns
    ref_cols = {f: ref_df[f].dropna() for f in cfg.features}

    # Process stream in batches
    batch_idx = 0
    for batch in stream_in_batches(args.stream, cfg.batch_size):
        batch_idx += 1
        # Skip if features missing in batch (simple behavior for scaffold)
        if any(f not in batch.columns for f in cfg.features):
            continue

        events = []
        for f in cfg.features:
            results = {}

            if "psi" in detectors:
                psi_res = detectors["psi"].compute(ref_cols[f], batch[f])
                results["psi"] = psi_res

            if "ks" in detectors:
                ks_res = detectors["ks"].compute(ref_cols[f], batch[f])
                results["ks"] = ks_res

            alerts = check_alerts(f, results, cfg)
            for alert in alerts:
                ev = {
                    "batch": batch_idx,
                    "feature": f,
                    "detectors": results,
                    "alert": alert,
                }
                alerter.send(ev)
                events.append(ev)

        # Demo: also log a compact per-batch metrics summary
        summary = {
            "batch": batch_idx,
            "metrics": {
                f: {k: {kk: float(vv) if isinstance(vv, (int, float)) else vv
                        for kk, vv in res.items() if kk in ("psi", "stat", "pvalue")}
                    for k, res in detectors.items()}
                for f in cfg.features
            }
        }
        # (Omitted: write to a metrics store. Keep scaffold minimal.)

if __name__ == "__main__":
    main()
