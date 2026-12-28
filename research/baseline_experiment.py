"""Cross-dataset baseline with adaptation.

Usage: python baseline_experiment.py source.csv target.csv
"""
import sys
import time

import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split

ROWS = 200_000  # rows sampled per dataset; lower this if memory runs out
SHARES = (0.001, 0.0025, 0.005, 0.01)  # local labelled data to try
# Identifiers would let the model memorise a network instead of behaviour.
DROP = ["IPV4_SRC_ADDR", "IPV4_DST_ADDR", "L4_SRC_PORT", "L4_DST_PORT",
        "MIN_TTL", "MAX_TTL", "Label", "Attack"]


def load(path, seed):
    total = sum(len(c) for c in pd.read_csv(path, usecols=["Label"], chunksize=500_000))
    share = min(1.0, ROWS / total)
    parts = [c.sample(frac=share, random_state=seed)
             for c in pd.read_csv(path, chunksize=100_000)]
    data = pd.concat(parts, ignore_index=True)
    # Cap infinite and extremely large values so the model can read them.
    numbers = data.select_dtypes("float").columns
    data[numbers] = data[numbers].clip(-1e30, 1e30)
    return data


def evaluate(name, x, y, test_x, test_y, seed):
    model = RandomForestClassifier(n_estimators=50, max_depth=15,
                                   n_jobs=-1, random_state=seed)
    start = time.time()
    model.fit(x, y)
    seconds = time.time() - start
    pred = model.predict(test_x)
    normal = test_y == 0
    return {
        "setting": name,
        "precision": precision_score(test_y, pred, zero_division=0),
        "recall": recall_score(test_y, pred, zero_division=0),
        "macro_f1": f1_score(test_y, pred, average="macro"),
        "false_positive_rate": float((pred[normal] == 1).mean()),
        "train_seconds": seconds,
    }


def run(source_path, target_path, seed):
    print(f"Run {seed} of 3: loading data...", flush=True)
    source, target = load(source_path, seed), load(target_path, seed)
    features = [c for c in source.columns if c in target.columns and c not in DROP]
    sx, sy = source[features], source["Label"]
    sx_train, sx_test, sy_train, sy_test = train_test_split(
        sx, sy, test_size=0.3, stratify=sy, random_state=seed)
    pool_x, test_x, pool_y, test_y = train_test_split(
        target[features], target["Label"], test_size=0.3,
        stratify=target["Label"], random_state=seed)

    print(f"Run {seed} of 3: training models...", flush=True)
    results = [
        evaluate("same network", sx_train, sy_train, sx_test, sy_test, seed),
        evaluate("new network, 0% local", sx_train, sy_train, test_x, test_y, seed),
    ]
    for share in SHARES:
        local_x, _, local_y, _ = train_test_split(
            pool_x, pool_y, train_size=share, stratify=pool_y, random_state=seed)
        results.append(evaluate(
            f"combined, {share:.2%} local",
            pd.concat([sx_train, local_x]), pd.concat([sy_train, local_y]),
            test_x, test_y, seed))
        results.append(evaluate(
            f"local only, {share:.2%}", local_x, local_y, test_x, test_y, seed))
    return results


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    rows = []
    for seed in (1, 2, 3):
        rows += run(sys.argv[1], sys.argv[2], seed)
    table = pd.DataFrame(rows).groupby("setting", sort=False).mean()
    print(table.round(3).to_string())
    table.to_csv("results.csv")