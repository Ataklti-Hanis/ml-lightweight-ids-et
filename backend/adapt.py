import json
import os
import shutil

import joblib
import pandas as pd
from flask import Blueprint, jsonify, request, session
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import f1_score, recall_score
from sklearn.model_selection import train_test_split

from database import run
from detector import current, numbers, reload
from users import is_disabled

adapt = Blueprint("adapt", __name__)


@adapt.before_request
def administrators_only():
    name = session.get("username")
    if not name or is_disabled(name):
        return jsonify(error="Please sign in again."), 401
    if session.get("role") != "administrator":
        return jsonify(error="Only an administrator can do this."), 403


def measure(model, x, y):
    predicted = model.predict(x)
    return {"recall": recall_score(y, predicted, zero_division=0),
            "f1": f1_score(y, predicted, average="macro"),
            "false_alarms": float((predicted[y == 0] == 1).mean())}


def reviewed_flows(test_x):
    """Return reviewed alerts as training rows, leaving out any test flows."""
    features = current["features"]
    rows = run("""SELECT features, status FROM alerts
                  WHERE status IN ('confirmed', 'false alarm') AND features != ''""")
    records = []
    for row in rows:
        values = json.loads(row["features"])
        if set(values) == set(features):
            values["Label"] = 1 if row["status"] == "confirmed" else 0
            records.append(values)
    table = pd.DataFrame(records, columns=features + ["Label"]).drop_duplicates()
    seen = set(map(tuple, test_x.fillna(-1).to_numpy()))
    keep = [tuple(v) not in seen for v in table[features].fillna(-1).to_numpy()]
    table = table[keep]
    return table[features].astype("float64"), table["Label"].astype("int64")


@adapt.post("/api/model/train")
def train():
    file = request.files.get("file")
    if not file or not file.filename.lower().endswith(".csv"):
        return jsonify(error="Choose a .csv file."), 400
    try:
        data = pd.read_csv(file)
        if "Label" not in data or not data["Label"].isin([0, 1]).all():
            raise ValueError("The file needs a Label column containing only 0 and 1.")
        y = data["Label"]
        counts = y.value_counts()
        if len(data) < 300 or len(counts) < 2 or counts.min() < 20:
            raise ValueError("Use at least 300 flows, with 20 or more of each label.")
        x = numbers(data)
    except ValueError as error:
        return jsonify(error=str(error)), 400

    train_x, test_x, train_y, test_y = train_test_split(
        x, y, test_size=0.3, stratify=y, random_state=1)
    added = 0
    if request.form.get("reviews") == "yes":
        review_x, review_y = reviewed_flows(test_x)
        added = len(review_y)
        if added:
            train_x = pd.concat([train_x, review_x])
            train_y = pd.concat([train_y, review_y])
    model = RandomForestClassifier(n_estimators=50, max_depth=15, random_state=1)
    model.fit(train_x, train_y)
    joblib.dump({"model": model, "features": current["features"]}, "candidate.joblib")
    return jsonify(flows=len(data), tested=len(test_y), reviews=added,
                   current=measure(current["model"], test_x, test_y),
                   candidate=measure(model, test_x, test_y))


@adapt.post("/api/model/activate")
def activate():
    if not os.path.exists("candidate.joblib"):
        return jsonify(error="Train a new model first."), 400
    shutil.copy("model.joblib", "model_previous.joblib")
    os.replace("candidate.joblib", "model.joblib")
    reload()
    return jsonify(message="The new model is now active.")


@adapt.post("/api/model/restore")
def restore():
    if not os.path.exists("model_previous.joblib"):
        return jsonify(error="There is no previous model."), 400
    shutil.copy("model_previous.joblib", "model.joblib")
    reload()
    return jsonify(message="The previous model is active again.")