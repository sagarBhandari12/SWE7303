import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

os.environ["DATABASE_URL"] = "sqlite:///./test_bookings.db"
os.environ["NOTIFICATION_URL"] = "http://127.0.0.1:9"  # unreachable on purpose
os.environ["NOTIFICATION_TIMEOUT_SECONDS"] = "0.5"
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import jwt  # noqa: E402
import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app import notifier  # noqa: E402
from app.config import JWT_SECRET  # noqa: E402
from app.db import Base, engine  # noqa: E402
from app.main import app  # noqa: E402


def auth(user_id: int, role: str) -> dict:
    """Mint a token exactly as the User Service would (shared HS256 key)."""
    now = datetime.now(timezone.utc)
    token = jwt.encode({"sub": str(user_id), "role": role, "iat": now,
                        "exp": now + timedelta(minutes=5)}, JWT_SECRET, algorithm="HS256")
    return {"Authorization": f"Bearer {token}"}


STAFF = auth(100, "staff")
STUDENT_A = auth(1, "student")
STUDENT_B = auth(2, "student")


@pytest.fixture()
def sent(monkeypatch):
    """Replace the HTTP call to the Notification Service with a recorder."""
    calls = []
    monkeypatch.setattr(notifier, "send_notification",
                        lambda uid, msg, rid: calls.append((uid, msg)) or True)
    return calls


@pytest.fixture()
def client():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    with TestClient(app) as c:
        yield c
    Base.metadata.drop_all(bind=engine)


def make_slot(client, hours_from_now=24):
    start = datetime.now(timezone.utc) + timedelta(hours=hours_from_now)
    r = client.post("/api/slots", headers=STAFF, json={
        "start_time": start.isoformat(), "end_time": (start + timedelta(minutes=30)).isoformat(),
        "location": "Student Services, Room 2.14"})
    assert r.status_code == 201, r.text
    return r.json()
