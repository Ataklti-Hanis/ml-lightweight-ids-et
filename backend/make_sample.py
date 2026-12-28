import pandas as pd

data = pd.read_csv("../ids-research/NF-UNSW-NB15-v2.csv", nrows=100_000)
data.sample(500, random_state=1).to_csv("sample_flows.csv", index=False)
print("Created sample_flows.csv")