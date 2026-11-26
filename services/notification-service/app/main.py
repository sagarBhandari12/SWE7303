"""Notification Service: stores and serves appointment notifications."""
import hmac
import time
import uuid
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, Header, HTTPException, Request, status
from sqlalchemy import select, text
from sqlalchemy.orm import Session

from . import models, schemas
from .config import INTERNAL_API_KEY, SERVICE_NAME, VERSION
from .db import get_db, init_schema
from .logging_config import configure_logging
from .security import current_claims

logger = configure_logging()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_schema()
    logger.info("service started")
    yield


app = FastAPI(title="Campus Appointments - Notification Service", version=VERSION,
              lifespan=lifespan)


@app.middleware("http")
async def access_log(request: Request, call_next):
    request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
    start = time.perf_counter()
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    logger.info("request", extra={
        "request_id": request_id, "method": request.method, "path": request.url.path,
        "status": response.status_code,
        "duration_ms": round((time.perf_counter() - start) * 1000, 2)})
    return response


@app.get("/health")
@app.get("/api/notifications/health")
def health(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, "database unavailable") from None
    return {"status": "ok", "service": SERVICE_NAME, "version": VERSION}


def internal_only(x_internal_key: str | None = Header(default=None)) -> None:
    """Only other services (holding the internal key) may create notifications."""
    if x_internal_key is None or not hmac.compare_digest(x_internal_key, INTERNAL_API_KEY):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Internal key required")


@app.post("/api/notifications", response_model=schemas.NotificationOut, status_code=201,
          dependencies=[Depends(internal_only)])
def create_notification(body: schemas.NotificationCreate, db: Session = Depends(get_db)):
    note = models.Notification(**body.model_dump())
    db.add(note)
    db.commit()
    db.refresh(note)
    return note


@app.get("/api/notifications", response_model=list[schemas.NotificationOut])
def my_notifications(unread_only: bool = False, claims: dict = Depends(current_claims),
                     db: Session = Depends(get_db)):
    """The caller's notifications, newest first; ?unread_only=true hides read ones."""
    query = (select(models.Notification).where(models.Notification.user_id == int(claims["sub"]))
             .order_by(models.Notification.id.desc()))
    if unread_only:
        query = query.where(models.Notification.is_read.is_(False))
    return db.scalars(query).all()


@app.patch("/api/notifications/{note_id}/read", response_model=schemas.NotificationOut)
def mark_read(note_id: int, claims: dict = Depends(current_claims), db: Session = Depends(get_db)):
    note = db.get(models.Notification, note_id)
    if note is None or note.user_id != int(claims["sub"]):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Notification not found")
    note.is_read = True
    db.commit()
    db.refresh(note)
    return note


@app.delete("/api/notifications/{note_id}", status_code=204)
def delete_notification(note_id: int, claims: dict = Depends(current_claims),
                        db: Session = Depends(get_db)):
    note = db.get(models.Notification, note_id)
    if note is None or note.user_id != int(claims["sub"]):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Notification not found")
    db.delete(note)
    db.commit()
