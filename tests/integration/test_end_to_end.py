"""Integration tests: run against the whole stack through the gateway/ALB.

Locally:   docker compose up --build -d && BASE_URL=http://localhost:8080 pytest tests/integration
Jenkins:   run in the "Integration tests" stage against the Compose stack.
Post-deploy smoke: BASE_URL=http://<alb-dns-name> pytest tests/integration -m smoke
"""
import os
import uuid
from datetime import datetime, timedelta, timezone

import httpx
import pytest

BASE_URL = os.getenv("BASE_URL", "http://localhost:8080")
client = httpx.Client(base_url=BASE_URL, timeout=10)


def _user(role: str) -> dict:
    email = f"{role}-{uuid.uuid4().hex[:8]}@example.ac.uk"
    r = client.post("/api/users", json={"email": email, "full_name": f"IT {role}",
                                        "password": "IntegrationPass9!", "role": role})
    assert r.status_code == 201, r.text
    token = client.post("/api/auth/login", json={"email": email,
                                                 "password": "IntegrationPass9!"}).json()["access_token"]
    return {"id": r.json()["id"], "h": {"Authorization": f"Bearer {token}"}}


@pytest.mark.smoke
@pytest.mark.parametrize("path", ["/api/users/health", "/api/bookings/health",
                                  "/api/notifications/health", "/"])
def test_i01_every_service_healthy_through_gateway(path):
    assert client.get(path).status_code == 200


def test_i02_full_booking_journey_across_three_services():
    staff, student = _user("staff"), _user("student")
    start = datetime.now(timezone.utc) + timedelta(days=1)
    slot = client.post("/api/slots", headers=staff["h"], json={
        "start_time": start.isoformat(), "end_time": (start + timedelta(minutes=30)).isoformat(),
        "location": "Careers Hub"}).json()
    # Token issued by user-service is accepted by booking-service (shared trust).
    booking = client.post("/api/bookings", headers=student["h"], json={"slot_id": slot["id"]})
    assert booking.status_code == 201
    # booking-service -> notification-service call reached the other service.
    notes = client.get("/api/notifications", headers=student["h"]).json()
    assert any(f"Booking {booking.json()['id']} confirmed" in n["message"] for n in notes)
    # A second student cannot take the same slot.
    other = _user("student")
    assert client.post("/api/bookings", headers=other["h"],
                       json={"slot_id": slot["id"]}).status_code == 409
    # Cancellation releases the slot for the other student.
    assert client.delete(f"/api/bookings/{booking.json()['id']}",
                         headers=student["h"]).json()["status"] == "cancelled"
    assert client.post("/api/bookings", headers=other["h"],
                       json={"slot_id": slot["id"]}).status_code == 201


def test_i03_notification_endpoint_not_writable_from_outside():
    r = client.post("/api/notifications", json={"user_id": 1, "message": "spoof"})
    assert r.status_code == 401


def test_i04_version_reported_by_health_matches_build():
    expected = os.getenv("EXPECTED_VERSION")
    if not expected:
        pytest.skip("EXPECTED_VERSION not set (only checked in the pipeline)")
    assert client.get("/api/bookings/health").json()["version"] == expected
