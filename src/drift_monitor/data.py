from __future__ import annotations
import pandas as pd
from typing import Iterator

def load_csv(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    return df

def stream_in_batches(path: str, batch_size: int) -> Iterator[pd.DataFrame]:
    reader = pd.read_csv(path, chunksize=batch_size)
    for chunk in reader:
        yield chunk.reset_index(drop=True)
