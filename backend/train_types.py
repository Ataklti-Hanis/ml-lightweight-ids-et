from pathlib import Path

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report
from sklearn.model_selection import train_test_split

PATH = Path(__file__).parents[2] / "ids-research" / "NF-UNSW-NB15-v2.csv"
features = joblib.load("model.joblib")["features"]

# Learn only from attack flows.
data = pd.concat(c[c["Label"] == 1] for c in pd.read_csv(PATH, chunksize=100_000))
x = data[features].astype("float64").clip(-1e30, 1e30)
train_x, test_x, train_y, test_y = train_test_split(
    x, data["Attack"], test_size=0.3, stratify=data["Attack"], random_state=1)

model = RandomForestClassifier(n_estimators=50, max_depth=20, n_jobs=-1, random_state=1)
model.fit(train_x, train_y)
print(classification_report(test_y, model.predict(test_x), zero_division=0))
joblib.dump(model, "types.joblib")
print("Saved types.joblib")