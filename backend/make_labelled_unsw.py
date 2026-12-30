from pathlib import Path

import pandas as pd

source = Path(__file__).parents[2] / "ids-research" / "NF-UNSW-NB15-v2.csv"
parts = [c.sample(frac=0.0013, random_state=7)
         for c in pd.read_csv(source, chunksize=100_000)]
data = pd.concat(parts)
data.to_csv("labelled_unsw.csv", index=False)
print(len(data), "flows,", int(data["Label"].sum()), "attacks")