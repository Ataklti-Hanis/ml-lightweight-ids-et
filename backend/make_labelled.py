from pathlib import Path

import pandas as pd

source = Path(__file__).parents[2] / "ids-research" / "NF-CSE-CIC-IDS2018-v2.csv"
parts = [c.sample(frac=0.00016, random_state=1)
         for c in pd.read_csv(source, chunksize=100_000)]
data = pd.concat(parts)
data.to_csv("labelled_flows.csv", index=False)
print(len(data), "flows saved to labelled_flows.csv")