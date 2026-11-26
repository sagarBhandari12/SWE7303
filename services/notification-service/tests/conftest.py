import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

os.environ["DATABASE_URL"] = "sqlite:///./test_notifications.db"
os.environ["INTERNAL_API_KEY"] = "test-internal-key"
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import jwt  # noqa: E402
import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.config import JWT_SECRET  # noqa: E402
from app.db import Base, engine  # noqa: E402
from app.main import app  # noqa: E402

INTERNAL = {"X-Internal-Key": "test-internal-key"}


def auth(user_id: int, role: str = "student") -> dict:
    now = datetime.now(timezone.utc)
    token = jwt.encode({"sub": str(user_id), "role": role, "iat": now,
                        "exp": now + timedelta(minutes=5)}, JWT_SECRET, algorithm="HS256")
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture()
def client():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    with TestClient(app) as c:
        yield c
    Base.metadata.drop_all(bind=engine)
