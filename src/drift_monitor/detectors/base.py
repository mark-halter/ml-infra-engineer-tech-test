from __future__ import annotations
import abc
import pandas as pd
import numpy as np
from typing import Dict, Any

class DetectorResult(dict):
    pass

class Detector(abc.ABC):
    @abc.abstractmethod
    def name(self) -> str:
        ...

    @abc.abstractmethod
    def compute(self, ref: pd.Series, cur: pd.Series) -> DetectorResult:
        ...

    @staticmethod
    def ensure_numeric(series: pd.Series) -> np.ndarray:
        arr = pd.to_numeric(series, errors="coerce").astype(float).values
        return arr[~np.isnan(arr)]
