from __future__ import annotations
import argparse
import numpy as np
import pandas as pd

def main():
    parser = argparse.ArgumentParser(description="Simulate a streaming CSV with optional drift.")
    parser.add_argument("--out", default="data/stream.csv")
    parser.add_argument("--rows", type=int, default=2000)
    parser.add_argument("--drift_at", type=int, default=1000, help="Row index where drift starts.")
    parser.add_argument("--seed", type=int, default=13)
    args = parser.parse_args()

    rng = np.random.default_rng(args.seed)
    n = args.rows
    drift_at = max(0, min(n, args.drift_at))

    # Before drift
    f1_pre = rng.normal(loc=0.0, scale=1.0, size=drift_at)
    f2_pre = rng.gamma(shape=2.0, scale=2.0, size=drift_at)

    # After drift (shift mean and scale)
    f1_post = rng.normal(loc=0.8, scale=1.4, size=n - drift_at)
    f2_post = rng.gamma(shape=3.0, scale=1.8, size=n - drift_at)

    f_num1 = np.concatenate([f1_pre, f1_post])
    f_num2 = np.concatenate([f2_pre, f2_post])

    # Optional label (not used by detectors but included for realism)
    label = (f_num1 + rng.normal(0, 1, size=n) > 0.5).astype(int)

    df = pd.DataFrame({"f_num1": f_num1, "f_num2": f_num2, "label": label})
    df.to_csv(args.out, index=False)
    print(f"Wrote stream CSV to {args.out}")

if __name__ == "__main__":
    main()
