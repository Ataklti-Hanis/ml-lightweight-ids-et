import time
from pathlib import Path

import pandas as pd

from detector import detect

PATH = Path(__file__).parents[2] / "ids-research" / "NF-UNSW-NB15-v2.csv"
data = pd.read_csv(PATH, nrows=100_000)
times = []
for _ in range(5):
    start = time.perf_counter()
    detect(data)
    times.append(time.perf_counter() - start)
middle = sorted(times)[2]
print(f"{len(data)} flows in {middle:.2f} s: {len(data) / middle:,.0f} flows per second")