"""Uses the active model to find suspicious flows."""
import joblib
import pandas as pd

ADDRESSES = ["IPV4_SRC_ADDR", "IPV4_DST_ADDR"]
current = {}


def reload():
    # Only load model files that this system created.
    current.update(joblib.load("model.joblib"))


def numbers(data):
    """Return the model's input columns as safe numbers."""
    missing = [c for c in ADDRESSES + current["features"] if c not in data.columns]
    if missing:
        raise ValueError("Missing columns: " + ", ".join(missing[:5]))
    x = data[current["features"]].apply(pd.to_numeric, errors="coerce")
    return x.astype("float64").clip(-1e30, 1e30)


def detect(data):
    """Return (source, destination, score) for each suspicious flow."""
    model = current["model"]
    scores = model.predict_proba(numbers(data))[:, list(model.classes_).index(1)]
    return [(str(s), str(d), float(score))
            for s, d, score in zip(data[ADDRESSES[0]], data[ADDRESSES[1]], scores)
            if score > 0.5]


reload()