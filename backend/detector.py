"""Uses the active models to find suspicious flows and name their type."""
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

ADDRESSES = ["IPV4_SRC_ADDR", "IPV4_DST_ADDR"]
current = {}


def reload():
    # Only load model files that this system created.
    current.update(joblib.load("model.joblib"))
    current["types"] = joblib.load("types.joblib") if Path("types.joblib").exists() else None


def numbers(data):
    """Return the model's input columns as safe numbers."""
    missing = [c for c in ADDRESSES + current["features"] if c not in data.columns]
    if missing:
        raise ValueError("Missing columns: " + ", ".join(missing[:5]))
    x = data[current["features"]].apply(pd.to_numeric, errors="coerce")
    return x.astype("float64").clip(-1e30, 1e30)


def detect(data):
    """Return (source, destination, score, type) for each suspicious flow."""
    x = numbers(data)
    model = current["model"]
    scores = model.predict_proba(x)[:, list(model.classes_).index(1)]
    hits = scores > 0.5
    kinds = np.full(len(data), "unknown", dtype=object)
    if current["types"] is not None and hits.any():
        kinds[hits] = current["types"].predict(x[hits])
    return [(str(s), str(d), float(score), str(kind))
            for s, d, score, kind, hit
            in zip(data[ADDRESSES[0]], data[ADDRESSES[1]], scores, kinds, hits)
            if hit]


reload()