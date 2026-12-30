import sys

import pandas as pd

import baseline_experiment as experiment

experiment.DROP += ["MIN_IP_PKT_LEN", "SHORTEST_FLOW_PKT"]

if len(sys.argv) != 3:
    sys.exit("Usage: python check_shortcut.py source.csv target.csv")

rows = []
for seed in (1, 2, 3):
    rows += experiment.run(sys.argv[1], sys.argv[2], seed)
table = pd.DataFrame(rows).groupby("setting", sort=False).mean()
print(table.round(3).to_string())
table.to_csv("results_no_packet_size.csv")