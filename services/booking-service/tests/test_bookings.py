"""Unit/API tests for the Booking Service (IDs match the report's test matrix)."""
from datetime import datetime, timedelta, timezone

from conftest import STAFF, STUDENT_A, STUDENT_B, make_slot


def test_b01_health_reports_ok(client):
    assert client.get("/health").json()["status"] == "ok"


def test_b02_staff_creates_slot_and_it_is_listed(client):
    slot = make_slot(client)
    listed = client.get("/api/slots", headers=STUDENT_A).json()
    assert [s["id"] for s in listed] == [slot["id"]]


def test_b03_student_cannot_create_slot(client):
    start = datetime.now(timezone.utc)
    r = client.post("/api/slots", headers=STUDENT_A, json={
        "start_time": start.isoformat(), "end_time": (start + timedelta(hours=1)).isoformat(),
        "location": "Library"})
    assert r.status_code == 403


def test_b04_slot_end_before_start_rejected(client):
    start = datetime.now(timezone.utc)
    r = client.post("/api/slots", headers=STAFF, json={
        "start_time": start.isoformat(), "end_time": (start - timedelta(hours=1)).isoformat(),
        "location": "Library"})
    assert r.status_code == 422


def test_b05_student_books_slot_and_notification_sent(client, sent):
    slot = make_slot(client)
    r = client.post("/api/bookings", headers=STUDENT_A, json={"slot_id": slot["id"], "notes": "Visa"})
    assert r.status_code == 201
    assert r.json()["status"] == "confirmed"
    assert sent == [(1, f"Booking {r.json()['id']} confirmed for slot {slot['id']}")]
    assert client.get("/api/slots", headers=STUDENT_A).json() == []  # no longer available


def test_b06_double_booking_rejected(client, sent):
    slot = make_slot(client)
    assert client.post("/api/bookings", headers=STUDENT_A, json={"slot_id": slot["id"]}).status_code == 201
    assert client.post("/api/bookings", headers=STUDENT_B, json={"slot_id": slot["id"]}).status_code == 409


def test_b07_reschedule_moves_booking_and_frees_old_slot(client, sent):
    first, second = make_slot(client, 24), make_slot(client, 48)
    booking = client.post("/api/bookings", headers=STUDENT_A, json={"slot_id": first["id"]}).json()
    r = client.put(f"/api/bookings/{booking['id']}", headers=STUDENT_A, json={"slot_id": second["id"]})
    assert r.status_code == 200 and r.json()["slot_id"] == second["id"]
    available = [s["id"] for s in client.get("/api/slots", headers=STUDENT_A).json()]
    assert available == [first["id"]]


def test_b08_cancel_releases_slot(client, sent):
    slot = make_slot(client)
    booking = client.post("/api/bookings", headers=STUDENT_A, json={"slot_id": slot["id"]}).json()
    r = client.delete(f"/api/bookings/{booking['id']}", headers=STUDENT_A)
    assert r.status_code == 200 and r.json()["status"] == "cancelled"
    assert len(client.get("/api/slots", headers=STUDENT_B).json()) == 1


def test_b09_student_cannot_access_another_students_booking(client, sent):
    slot = make_slot(client)
    booking = client.post("/api/bookings", headers=STUDENT_A, json={"slot_id": slot["id"]}).json()
    assert client.get(f"/api/bookings/{booking['id']}", headers=STUDENT_B).status_code == 403


def test_b10_booking_succeeds_when_notification_service_is_down(client):
    # No `sent` fixture: the real notifier targets an unreachable port.
    slot = make_slot(client)
    r = client.post("/api/bookings", headers=STUDENT_A, json={"slot_id": slot["id"]})
    assert r.status_code == 201


def test_b11_requests_without_token_rejected(client):
    assert client.get("/api/slots").status_code == 401
    assert client.post("/api/bookings", json={"slot_id": 1}).status_code == 401


def test_b12_booking_unknown_slot_returns_404(client, sent):
    assert client.post("/api/bookings", headers=STUDENT_A, json={"slot_id": 999}).status_code == 404


def test_b13_staff_lists_bookings_on_their_slots(client, sent):
    slot = make_slot(client)
    client.post("/api/bookings", headers=STUDENT_A, json={"slot_id": slot["id"]})
    assert len(client.get("/api/bookings", headers=STAFF).json()) == 1


def test_b14_staff_marks_booking_completed(client, sent):
    slot = make_slot(client)
    booking = client.post("/api/bookings", headers=STUDENT_A, json={"slot_id": slot["id"]}).json()
    r = client.patch(f"/api/bookings/{booking['id']}/status", headers=STAFF,
                     json={"status": "completed"})
    assert r.status_code == 200 and r.json()["status"] == "completed"
    assert sent[-1] == (1, f"Booking {booking['id']} marked completed")


def test_b15_status_rules_enforced(client, sent):
    slot = make_slot(client)
    booking = client.post("/api/bookings", headers=STUDENT_A, json={"slot_id": slot["id"]}).json()
    url = f"/api/bookings/{booking['id']}/status"
    assert client.patch(url, headers=STUDENT_A, json={"status": "completed"}).status_code == 403
    assert client.patch(url, headers=STAFF, json={"status": "archived"}).status_code == 422
    assert client.patch(url, headers=STAFF, json={"status": "no_show"}).status_code == 200
    # Terminal states cannot change again, be rescheduled or be cancelled.
    assert client.patch(url, headers=STAFF, json={"status": "completed"}).status_code == 409
    r = client.put(f"/api/bookings/{booking['id']}", headers=STUDENT_A, json={"notes": "x"})
    assert r.status_code == 409
    assert client.delete(f"/api/bookings/{booking['id']}", headers=STUDENT_A).status_code == 409


def test_b16_staff_from_another_slot_cannot_change_status(client, sent):
    from conftest import auth
    slot = make_slot(client)
    booking = client.post("/api/bookings", headers=STUDENT_A, json={"slot_id": slot["id"]}).json()
    other_staff = auth(200, "staff")
    r = client.patch(f"/api/bookings/{booking['id']}/status", headers=other_staff,
                     json={"status": "completed"})
    assert r.status_code == 404


def test_b17_slot_owner_can_read_booking_details(client, sent):
    slot = make_slot(client)
    booking = client.post("/api/bookings", headers=STUDENT_A,
                          json={"slot_id": slot["id"], "notes": "CV review"}).json()
    r = client.get(f"/api/bookings/{booking['id']}", headers=STAFF)
    assert r.status_code == 200 and r.json()["notes"] == "CV review"


def test_b18_fault_injection_modes(client, monkeypatch):
    """Rollback tests switch these on in a task definition; off by default."""
    from app import main
    assert client.get("/health").status_code == 200
    monkeypatch.setattr(main, "FAULT_INJECTION", "unhealthy")
    assert client.get("/health").status_code == 503
    monkeypatch.setattr(main, "FAULT_INJECTION", "errors")
    assert client.get("/health").status_code == 200            # load balancer still sees healthy tasks
    assert client.get("/api/bookings/health").status_code == 500  # but user-facing calls fail
