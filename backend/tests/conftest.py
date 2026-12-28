import os
import sys
from pathlib import Path

import joblib
import pandas as pd
import pytest
from sklearn.ensemble import RandomForestClassifier

BACKEND = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND))
PASSWORD = "Test-password-123!"
HEADERS = {"X-Requested-With": "ids"}


@pytest.fixture(scope="session")
def system(tmp_path_factory):
    """Start the app inside a temporary folder."""
    old = os.getcwd()
    os.chdir(tmp_path_factory.mktemp("ids"))
    x = pd.DataFrame({"IN_BYTES": [0, 1] * 50})
    model = RandomForestClassifier(n_estimators=5, random_state=1).fit(x, [0, 1] * 50)
    joblib.dump({"model": model, "features": ["IN_BYTES"]}, "model.joblib")
    import app
    import database
    yield app, database
    os.chdir(old)


@pytest.fixture
def client(system):
    """A fresh, empty system with one user of each role."""
    app, database = system
    for table in ("users", "alerts", "comments", "disabled_users"):
        database.run(f"DELETE FROM {table}")
    app.FAILED.clear()
    database.add_user("admin@test.com", PASSWORD, "administrator")
    database.add_user("tech@test.com", PASSWORD, "technician")
    return app.app.test_client()