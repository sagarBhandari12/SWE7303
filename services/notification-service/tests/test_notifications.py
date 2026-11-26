"""Unit/API tests for the Notification Service."""
from conftest import INTERNAL, auth


def test_n01_health_reports_ok(client):
    assert client.get("/health").json()["status"] == "ok"


def test_n02_internal_caller_creates_notification(client):
    r = client.post("/api/notifications", headers=INTERNAL, json={"user_id": 1, "message": "Booked"})
    assert r.status_code == 201 and r.json()["is_read"] is False


def test_n03_external_caller_without_key_rejected(client):
    r = client.post("/api/notifications", json={"user_id": 1, "message": "Spoofed"})
    assert r.status_code == 401
    r = client.post("/api/notifications", headers={"X-Internal-Key": "wrong"},
                    json={"user_id": 1, "message": "Spoofed"})
    assert r.status_code == 401


def test_n04_user_sees_only_own_notifications(client):
    client.post("/api/notifications", headers=INTERNAL, json={"user_id": 1, "message": "For 1"})
    client.post("/api/notifications", headers=INTERNAL, json={"user_id": 2, "message": "For 2"})
    mine = client.get("/api/notifications", headers=auth(1)).json()
    assert [n["message"] for n in mine] == ["For 1"]


def test_n05_mark_read_and_delete(client):
    note = client.post("/api/notifications", headers=INTERNAL,
                       json={"user_id": 1, "message": "Hi"}).json()
    assert client.patch(f"/api/notifications/{note['id']}/read", headers=auth(1)).json()["is_read"]
    assert client.patch(f"/api/notifications/{note['id']}/read", headers=auth(2)).status_code == 404
    assert client.delete(f"/api/notifications/{note['id']}", headers=auth(1)).status_code == 204


def test_n06_empty_message_rejected(client):
    r = client.post("/api/notifications", headers=INTERNAL, json={"user_id": 1, "message": ""})
    assert r.status_code == 422


def test_n07_listing_requires_valid_token(client):
    assert client.get("/api/notifications").status_code == 401
    bad = {"Authorization": "Bearer not.a.jwt"}
    assert client.get("/api/notifications", headers=bad).status_code == 401


def test_n08_unread_only_filter(client):
    first = client.post("/api/notifications", headers=INTERNAL, json={"user_id": 1, "message": "Old"}).json()
    client.post("/api/notifications", headers=INTERNAL, json={"user_id": 1, "message": "New"})
    client.patch(f"/api/notifications/{first['id']}/read", headers=auth(1))
    unread = client.get("/api/notifications?unread_only=true", headers=auth(1)).json()
    assert [n["message"] for n in unread] == ["New"]
    assert len(client.get("/api/notifications", headers=auth(1)).json()) == 2
