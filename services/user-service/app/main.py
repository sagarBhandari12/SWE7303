"""User/Profile Service: registration, login (JWT) and profile CRUD.

Routes are prefixed with /api/users and /api/auth so the Application Load
Balancer can route by path to this service's target group.
"""
import time
import uuid
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Request, status
from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from . import models, schemas
from .config import SERVICE_NAME, VERSION
from .db import Base, engine, get_db
from .logging_config import configure_logging
from .security import create_token, current_claims, hash_password, verify_password

logger = configure_logging()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    # Schema creation on start-up keeps the prototype simple. A production
    # system would run versioned Alembic migrations as a separate pipeline step
    # (see report section 6.5 on expand/contract migrations).
    Base.metadata.create_all(bind=engine)
    logger.info("service started")
    yield


app = FastAPI(title="Campus Appointments - User Service", version=VERSION, lifespan=lifespan)


@app.middleware("http")
async def access_log(request: Request, call_next):
    # Reuse the caller's correlation ID (or create one) so a single user action
    # can be traced across services in CloudWatch Logs Insights.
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
@app.get("/api/users/health")
def health(db: Session = Depends(get_db)):
    """Used by the ALB target group, the container HEALTHCHECK and the
    pipeline smoke test. It checks the database, not just the process."""
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, "database unavailable") from None
    return {"status": "ok", "service": SERVICE_NAME, "version": VERSION}


@app.post("/api/users", response_model=schemas.UserOut, status_code=201)
def register(body: schemas.UserCreate, db: Session = Depends(get_db)):
    user = models.User(email=body.email.lower(), full_name=body.full_name,
                       role=body.role, password_hash=hash_password(body.password))
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, "Email already registered") from None
    db.refresh(user)
    return user


@app.post("/api/auth/login", response_model=schemas.TokenOut)
def login(body: schemas.LoginRequest, db: Session = Depends(get_db)):
    user = db.scalar(select(models.User).where(models.User.email == body.email.lower()))
    # Same message for unknown email and wrong password (no user enumeration).
    if user is None or not verify_password(body.password, user.password_hash):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid credentials")
    return schemas.TokenOut(access_token=create_token(user.id, user.role))


def _authorise(user_id: int, claims: dict) -> None:
    # Users may only access their own profile; staff may read any profile.
    if int(claims["sub"]) != user_id and claims.get("role") != "staff":
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Not allowed")


@app.get("/api/users/{user_id}", response_model=schemas.UserOut)
def get_user(user_id: int, claims: dict = Depends(current_claims), db: Session = Depends(get_db)):
    _authorise(user_id, claims)
    user = db.get(models.User, user_id)
    if user is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "User not found")
    return user


@app.put("/api/users/{user_id}", response_model=schemas.UserOut)
def update_user(user_id: int, body: schemas.UserUpdate,
                claims: dict = Depends(current_claims), db: Session = Depends(get_db)):
    if int(claims["sub"]) != user_id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Not allowed")
    user = db.get(models.User, user_id)
    if user is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "User not found")
    if body.full_name is not None:
        user.full_name = body.full_name
    if body.password is not None:
        user.password_hash = hash_password(body.password)
    db.commit()
    db.refresh(user)
    return user


@app.delete("/api/users/{user_id}", status_code=204)
def delete_user(user_id: int, claims: dict = Depends(current_claims), db: Session = Depends(get_db)):
    if int(claims["sub"]) != user_id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Not allowed")
    user = db.get(models.User, user_id)
    if user is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "User not found")
    db.delete(user)
    db.commit()
