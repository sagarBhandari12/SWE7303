"""Unit/API tests for the User Service (test IDs match the report's test matrix)."""
from conftest import register_and_login


def test_u01_health_reports_ok(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_u02_register_returns_201_and_hides_password(client):
    user, _ = register_and_login(client)
    assert user["email"] == "student@example.ac.uk"
    assert "password" not in user and "password_hash" not in user


def test_u03_duplicate_email_rejected(client):
    register_and_login(client)
    r = client.post("/api/users", json={"email": "student@example.ac.uk", "full_name": "Again",
                                        "password": "CorrectHorse9!"})
    assert r.status_code == 409


def test_u04_invalid_email_and_short_password_rejected(client):
    r = client.post("/api/users", json={"email": "not-an-email", "full_name": "X Y",
                                        "password": "short"})
    assert r.status_code == 422


def test_u05_login_wrong_password_returns_401(client):
    register_and_login(client)
    r = client.post("/api/auth/login", json={"email": "student@example.ac.uk",
                                             "password": "WrongPassword1"})
    assert r.status_code == 401


def test_u06_profile_requires_token(client):
    user, _ = register_and_login(client)
    assert client.get(f"/api/users/{user['id']}").status_code == 401


def test_u07_user_cannot_read_another_profile(client):
    a, _ = register_and_login(client, "a@example.ac.uk")
    _, headers_b = register_and_login(client, "b@example.ac.uk")
    assert client.get(f"/api/users/{a['id']}", headers=headers_b).status_code == 403


def test_u08_update_and_delete_own_profile(client):
    user, headers = register_and_login(client)
    r = client.put(f"/api/users/{user['id']}", json={"full_name": "Renamed User"}, headers=headers)
    assert r.status_code == 200 and r.json()["full_name"] == "Renamed User"
    assert client.delete(f"/api/users/{user['id']}", headers=headers).status_code == 204
    assert client.get(f"/api/users/{user['id']}", headers=headers).status_code == 404


def test_u09_tampered_token_rejected(client):
    user, headers = register_and_login(client)
    bad = {"Authorization": headers["Authorization"][:-3] + "abc"}
    assert client.get(f"/api/users/{user['id']}", headers=bad).status_code == 401
