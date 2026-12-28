from pathlib import Path

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier

PATH = Path(__file__).parents[2] / "ids-research" / "NF-UNSW-NB15-v2.csv"
DROP = ["IPV4_SRC_ADDR", "IPV4_DST_ADDR", "L4_SRC_PORT", "L4_DST_PORT",
        "MIN_TTL", "MAX_TTL", "Label", "Attack"]

parts = [c.sample(frac=0.08, random_state=1)
         for c in pd.read_csv(PATH, chunksize=100_000)]
data = pd.concat(parts, ignore_index=True)
features = [c for c in data.columns if c not in DROP]
x = data[features].astype("float64").clip(-1e30, 1e30)

model = RandomForestClassifier(n_estimators=50, max_depth=15, n_jobs=-1, random_state=1)
model.fit(x, data["Label"])
joblib.dump({"model": model, "features": features}, "model.joblib")
print(f"Saved model.joblib, trained on {len(data)} flows.")