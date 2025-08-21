from __future__ import annotations
import numpy as np
import pandas as pd
from .base import Detector, DetectorResult

def _ecdf(x: np.ndarray):
    x = np.sort(x)
    n = x.size
    def func(v):
        return np.searchsorted(x, v, side="right") / n
    return func

def _ks_2samp(a: np.ndarray, b: np.ndarray):
    # Pure NumPy KS two-sample statistic and asymptotic p-value (approximation)
    a = np.sort(a)
    b = np.sort(b)
    na = a.size
    nb = b.size
    data_all = np.concatenate([a, b])
    cdf_a = np.searchsorted(a, data_all, side="right") / na
    cdf_b = np.searchsorted(b, data_all, side="right") / nb
    d = np.max(np.abs(cdf_a - cdf_b))
    # Asymptotic p-value (Massey, 1951) approximation
    en = np.sqrt(na * nb / (na + nb))
    lam = (en + 0.12 + 0.11 / en) * d
    # Compute Kolmogorov distribution Q_KS(lam) ≈ 2 ∑_{j=1..∞} (-1)^{j-1} e^{-2 j^2 lam^2}
    # Truncate the series.
    terms = [2 * ((-1)**(j-1)) * np.exp(-2 * (j**2) * (lam**2)) for j in range(1, 101)]
    pval = float(np.clip(np.sum(terms), 0.0, 1.0))
    return d, pval

class KSDetector(Detector):
    def name(self) -> str:
        return "ks"

    def compute(self, ref_s: pd.Series, cur_s: pd.Series) -> DetectorResult:
        ref = self.ensure_numeric(ref_s)
        cur = self.ensure_numeric(cur_s)
        if ref.size == 0 or cur.size == 0:
            return DetectorResult(stat=np.nan, pvalue=np.nan)
        stat, pvalue = _ks_2samp(ref, cur)
        return DetectorResult(stat=float(stat), pvalue=float(pvalue))
