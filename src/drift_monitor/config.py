from __future__ import annotations
import yaml
from dataclasses import dataclass
from typing import List, Dict, Any

@dataclass
class PSIConfig:
    enabled: bool = True
    alert_threshold: float = 0.25
    nbins: int = 10
    use_quantile_bins: bool = True

@dataclass
class KSConfig:
    enabled: bool = True
    pvalue_alert_threshold: float = 0.01

@dataclass
class AppConfig:
    features: List[str]
    batch_size: int = 200
    detectors: Dict[str, Any] = None

def load_config(path: str) -> AppConfig:
    with open(path, "r") as f:
        raw = yaml.safe_load(f)
    det = raw.get("detectors", {})
    psi_cfg = det.get("psi", {})
    ks_cfg = det.get("ks", {})
    return AppConfig(
        features=raw["features"],
        batch_size=int(raw.get("batch_size", 200)),
        detectors={
            "psi": PSIConfig(**psi_cfg),
            "ks": KSConfig(**ks_cfg),
        },
    )
