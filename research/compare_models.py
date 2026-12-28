"""Compare five models across networks.

Usage: python compare_models.py source.csv target.csv
"""
import sys
import time

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score, recall_score
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

ROWS = 200_000
SHARES = (0.0025, 0.005, 0.01)
DROP = ["IPV4_SRC_ADDR", "IPV4_DST_ADDR", "L4_SRC_PORT", "L4_DST_PORT",
        "MIN_TTL", "MAX_TTL", "Label", "Attack"]


def models(seed):
    return {
        "logistic regression": make_pipeline(
            StandardScaler(), LogisticRegression(max_iter=1000)),
        "decision tree": DecisionTreeClassifier(max_depth=15, random_state=seed),
        "random forest": RandomForestClassifier(
            n_estimators=50, max_depth=15, n_jobs=-1, random_state=seed),
        "gradient boosting": HistGradientBoostingClassifier(
            early_stopping=False, random_state=seed),
        "neural network": make_pipeline(
            StandardScaler(),
            MLPClassifier(hidden_layer_sizes=(32,), max_iter=50, random_state=seed)),
    }


def load(path, seed):
    total = sum(len(c) for c in pd.read_csv(path, usecols=["Label"], chunksize=500_000))
    share = min(1.0, ROWS / total)
    parts = [c.sample(frac=share, random_state=seed)
             for c in pd.read_csv(path, chunksize=100_000)]
    return pd.concat(parts, ignore_index=True)


def prepare(data, features):
    # Cap extreme values, then log-scale so all models can handle them.
    x = data[features].astype("float64").clip(-1e30, 1e30).fillna(0)
    return np.sign(x) * np.log1p(np.abs(x))


def run(source_path, target_path, seed):
    print(f"Run {seed} of 3: loading data...", flush=True)
    source, target = load(source_path, seed), load(target_path, seed)
    features = [c for c in source.columns if c in target.columns and c not in DROP]
    sx_train, sx_test, sy_train, sy_test = train_test_split(
        prepare(source, features), source["Label"], test_size=0.3,
        stratify=source["Label"], random_state=seed)
    pool_x, test_x, pool_y, test_y = train_test_split(
        prepare(target, features), target["Label"], test_size=0.3,
        stratify=target["Label"], random_state=seed)

    # (setting name, training data, training labels, test data, test labels)
    settings = [
        ("same network", sx_train, sy_train, sx_test, sy_test),
        ("0% local", sx_train, sy_train, test_x, test_y),
    ]
    for share in SHARES:
        local_x, _, local_y, _ = train_test_split(
            pool_x, pool_y, train_size=share, stratify=pool_y, random_state=seed)
        settings.append((f"local only {share:.2%}", local_x, local_y, test_x, test_y))
        settings.append((f"combined {share:.2%}",
                         pd.concat([sx_train, local_x]),
                         pd.concat([sy_train, local_y]), test_x, test_y))

    results = []
    for name in models(seed):
        print(f"Run {seed} of 3: {name}...", flush=True)
        for setting, x, y, tx, ty in settings:
            model = models(seed)[name]
            start = time.time()
            model.fit(x, y)
            seconds = time.time() - start
            pred = model.predict(tx)
            results.append({
                "model": name,
                "setting": setting,
                "recall": recall_score(ty, pred, zero_division=0),
                "macro_f1": f1_score(ty, pred, average="macro"),
                "false_positive_rate": float((pred[ty == 0] == 1).mean()),
                "train_seconds": seconds,
            })
    return results


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    rows = []
    for seed in (1, 2, 3):
        rows += run(sys.argv[1], sys.argv[2], seed)
    table = pd.DataFrame(rows).groupby(["model", "setting"], sort=False).mean()
    table.to_csv("results_models.csv")
    print(table.round(3).to_string())