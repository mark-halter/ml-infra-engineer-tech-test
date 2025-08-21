from __future__ import annotations
import numpy as np
import pandas as pd
from .base import Detector, DetectorResult

class PSIDetector(Detector):
    def __init__(self, nbins: int = 10, use_quantile_bins: bool = True):
        self.nbins = nbins
        self.use_quantile_bins = use_quantile_bins

    def name(self) -> str:
        return "psi"

    def _compute_bins(self, ref: np.ndarray):
        if self.use_quantile_bins:
            quantiles = np.linspace(0, 1, self.nbins + 1)
            bins = np.unique(np.quantile(ref, quantiles))
            if len(bins) < 2:
                bins = np.array([ref.min()-1e-6, ref.max()+1e-6])
        else:
            bins = np.linspace(ref.min(), ref.max(), self.nbins + 1)
        return bins

    def compute(self, ref_s: pd.Series, cur_s: pd.Series) -> DetectorResult:
        ref = self.ensure_numeric(ref_s)
        cur = self.ensure_numeric(cur_s)

        if ref.size == 0 or cur.size == 0:
            return DetectorResult(psi=np.nan, bins=[], ref_pct=[], cur_pct=[])

        bins = self._compute_bins(ref)
        ref_hist, _ = np.histogram(ref, bins=bins)
        cur_hist, _ = np.histogram(cur, bins=bins)

        # convert to proportions with small epsilon to avoid div-by-zero / log(0)
        eps = 1e-6
        ref_pct = (ref_hist + eps) / (ref_hist.sum() + eps * len(ref_hist))
        cur_pct = (cur_hist + eps) / (cur_hist.sum() + eps * len(cur_hist))

        psi_vals = (cur_pct - ref_pct) * np.log(cur_pct / ref_pct)
        psi = float(np.sum(psi_vals))

        return DetectorResult(psi=psi, bins=bins.tolist(), ref_pct=ref_pct.tolist(), cur_pct=cur_pct.tolist())
