import os
import sys
from pathlib import Path

# Isolated SQLite database and fast hashing for unit tests.
os.environ["DATABASE_URL"] = "sqlite:///./test_users.db"
os.environ["PBKDF2_ITERATIONS"] = "1000"
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.db import Base, engine  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture()
def client():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    with TestClient(app) as c:
        yield c
    Base.metadata.drop_all(bind=engine)


def register_and_login(client, email="student@example.ac.uk", role="student"):
    r = client.post("/api/users", json={"email": email, "full_name": "Test User",
                                        "password": "CorrectHorse9!", "role": role})
    assert r.status_code == 201, r.text
    token = client.post("/api/auth/login", json={"email": email,
                                                 "password": "CorrectHorse9!"}).json()["access_token"]
    return r.json(), {"Authorization": f"Bearer {token}"}
