"""Compare the columns and class counts of two NetFlow CSV files.

Usage: python inspect_datasets.py first.csv second.csv
"""
import sys
from collections import Counter

import pandas as pd


def inspect(path):
    labels, attacks, columns = Counter(), Counter(), []
    # Read in pieces so large files fit in memory.
    for chunk in pd.read_csv(path, chunksize=100_000):
        columns = list(chunk.columns)
        if "Label" in chunk:
            labels.update(chunk["Label"].value_counts().to_dict())
        if "Attack" in chunk:
            attacks.update(chunk["Attack"].value_counts().to_dict())
    print(f"\n{path}")
    print(f"Columns: {len(columns)}")
    print("Label counts (0 = normal, 1 = attack):", dict(labels))
    print("Attack types:", dict(attacks.most_common()))
    return set(columns)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    first, second = inspect(sys.argv[1]), inspect(sys.argv[2])
    print("\nShared columns:", sorted(first & second))
    print("Only in first:", sorted(first - second))
    print("Only in second:", sorted(second - first))
