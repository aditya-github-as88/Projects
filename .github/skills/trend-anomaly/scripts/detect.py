"""Compare each point with a robust (Theil-Sen) trend fitted on the previous N points."""
import argparse, json
import numpy as np
import pandas as pd

p = argparse.ArgumentParser()
for name in ("input", "out", "date-col", "value-col"):
    p.add_argument(f"--{name}", required=True)
p.add_argument("--window", type=int, default=14)
p.add_argument("--threshold", type=float, default=3.5)
a = p.parse_args()

df = pd.read_csv(a.input)
df = pd.DataFrame({"date": pd.to_datetime(df[a.date_col]),
                   "value": pd.to_numeric(df[a.value_col])}).dropna().sort_values("date")
y, w = df["value"].to_numpy(float), a.window
if len(y) <= w:
    raise SystemExit(f"Need more than {w} valid rows")

x = np.arange(w)
i, j = np.triu_indices(w, 1)
series, anomalies = [], []
for t, (date, value) in enumerate(zip(df["date"], y)):
    expected, score = None, 0.0
    if t >= w:
        past = y[t - w:t]
        slope = np.median((past[j] - past[i]) / (j - i))
        base = np.median(past - slope * x)
        resid = past - (base + slope * x)
        # the 1%-of-level floor stops a flat history from flagging tiny changes
        scale = max(1.4826 * np.median(np.abs(resid)), 0.01 * abs(np.median(past)), 1e-9)
        expected = float(base + slope * w)
        score = float((value - expected) / scale)
    row = {"date": str(date), "value": float(value),
           "expected": None if expected is None else round(expected, 2)}
    series.append(row)
    if abs(score) > a.threshold:
        anomalies.append({**row, "score": round(score, 2)})

with open(a.out, "w", encoding="utf-8") as f:
    json.dump({"rows": len(y), "anomaly_count": len(anomalies),
               "params": {"window": w, "threshold": a.threshold},
               "series": series, "anomalies": anomalies}, f)
