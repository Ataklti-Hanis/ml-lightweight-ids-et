from conftest import HEADERS, PASSWORD


def test_change_password(client):
    client.post("/api/login", json={"email": "tech@test.com", "password": PASSWORD},
                headers=HEADERS)
    new = "Another-password-456!"
    wrong = client.post("/api/password", json={"current": "no", "password": new},
                        headers=HEADERS)
    assert wrong.status_code == 400
    good = client.post("/api/password", json={"current": PASSWORD, "password": new},
                       headers=HEADERS)
    assert good.status_code == 200
    client.post("/api/logout", headers=HEADERS)
    again = client.post("/api/login", json={"email": "tech@test.com", "password": new},
                        headers=HEADERS)
    assert again.status_code == 200