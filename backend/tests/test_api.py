import io

from conftest import HEADERS, PASSWORD


def sign_in(client, email="admin@test.com", password=PASSWORD):
    return client.post("/api/login", json={"email": email, "password": password},
                       headers=HEADERS)


def upload(client, text, name="flows.csv", path="/api/upload"):
    return client.post(path, data={"file": (io.BytesIO(text.encode()), name)},
                       headers=HEADERS)


FLOWS = "IPV4_SRC_ADDR,IPV4_DST_ADDR,IN_BYTES\n10.0.0.1,10.0.0.2,1\n10.0.0.3,10.0.0.4,0\n"


def test_correct_sign_in(client):
    assert sign_in(client).status_code == 200


def test_wrong_password_is_refused(client):
    assert sign_in(client, password="wrong").status_code == 401


def test_repeated_failures_are_locked(client):
    for _ in range(5):
        sign_in(client, password="wrong")
    assert sign_in(client).status_code == 429


def test_pages_need_sign_in(client):
    assert client.get("/api/overview").status_code == 401


def test_request_without_header_is_refused(client):
    assert client.post("/api/login", json={}).status_code == 400


def test_technician_cannot_manage_team_or_model(client):
    sign_in(client, "tech@test.com")
    assert client.get("/api/users").status_code == 403
    assert upload(client, FLOWS, path="/api/model/train").status_code == 403


def test_weak_password_is_refused(client):
    sign_in(client)
    body = {"action": "add", "username": "new@test.com", "password": "short",
            "role": "technician"}
    assert client.post("/api/users", json=body, headers=HEADERS).status_code == 400


def test_disabled_user_cannot_sign_in(client):
    sign_in(client)
    body = {"action": "disable", "username": "tech@test.com"}
    client.post("/api/users", json=body, headers=HEADERS)
    client.post("/api/logout", headers=HEADERS)
    assert sign_in(client, "tech@test.com").status_code == 401


def test_invalid_files_are_rejected(client):
    sign_in(client)
    assert upload(client, FLOWS, name="flows.txt").status_code == 400
    assert upload(client, "a,b\n1,2\n").status_code == 400


def test_upload_review_and_comment(client):
    sign_in(client, "tech@test.com")
    assert upload(client, FLOWS).get_json() == {"checked": 2, "alerts": 1}
    alert_id = client.get("/api/alerts").get_json()["rows"][0]["id"]
    body = {"status": "false alarm", "comment": "Checked"}
    result = client.post(f"/api/alerts/{alert_id}", json=body, headers=HEADERS).get_json()
    assert result["alert"]["status"] == "false alarm"
    assert result["comments"][0]["body"] == "Checked"


def test_report_dates(client):
    sign_in(client)
    empty = client.get("/api/report?start=2000-01-01&end=2000-01-02")
    assert empty.get_json()["total"] == 0
    backwards = client.get("/api/report?start=2000-01-02&end=2000-01-01")
    assert backwards.status_code == 400


def test_training_file_needs_labels(client):
    sign_in(client)
    assert upload(client, FLOWS, path="/api/model/train").status_code == 400