import numpy as np
import pandas as pd
from drift_monitor.detectors.psi import PSIDetector
from drift_monitor.detectors.ks import KSDetector

def test_psi_changes_on_shift():
    ref = pd.Series(np.random.normal(0, 1, size=1000))
    cur = pd.Series(np.random.normal(1.0, 1, size=1000))
    psi = PSIDetector(nbins=10, use_quantile_bins=True).compute(ref, cur)["psi"]
    assert psi > 0.1  # loose sanity check

def test_ks_detects_shift():
    ref = pd.Series(np.random.normal(0, 1, size=1000))
    cur = pd.Series(np.random.normal(1.0, 1, size=1000))
    res = KSDetector().compute(ref, cur)
    assert res["pvalue"] < 0.05
