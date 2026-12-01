"""Booking Service: appointment slots and bookings (create, read, update, cancel)."""
import time
import uuid
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Request, status
from sqlalchemy import select, text, update
from sqlalchemy.orm import Session

from . import models, notifier, schemas
from .config import FAULT_INJECTION, SERVICE_NAME, VERSION
from .db import get_db, init_schema
from .logging_config import configure_logging
from .security import current_claims, require_role

logger = configure_logging()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_schema()
    logger.info("service started")
    yield


app = FastAPI(title="Campus Appointments - Booking Service", version=VERSION, lifespan=lifespan)


@app.middleware("http")
async def access_log(request: Request, call_next):
    request.state.request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
    start = time.perf_counter()
    response = await call_next(request)
    response.headers["X-Request-ID"] = request.state.request_id
    logger.info("request", extra={
        "request_id": request.state.request_id, "method": request.method,
        "path": request.url.path, "status": response.status_code,
        "duration_ms": round((time.perf_counter() - start) * 1000, 2)})
    return response


@app.get("/health")
@app.get("/api/bookings/health")
def health(request: Request, db: Session = Depends(get_db)):
    user_facing = request.url.path.startswith("/api/")
    if FAULT_INJECTION == "unhealthy" or (FAULT_INJECTION == "errors" and user_facing):
        code = 503 if FAULT_INJECTION == "unhealthy" else 500
        raise HTTPException(code, f"fault injected: {FAULT_INJECTION}")
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, "database unavailable") from None
    return {"status": "ok", "service": SERVICE_NAME, "version": VERSION}


# ----------------------------------------------------------------- slots ---
@app.post("/api/slots", response_model=schemas.SlotOut, status_code=201)
def create_slot(body: schemas.SlotCreate, claims: dict = Depends(require_role("staff")),
                db: Session = Depends(get_db)):
    slot = models.Slot(staff_id=int(claims["sub"]), **body.model_dump())
    db.add(slot)
    db.commit()
    db.refresh(slot)
    return slot


@app.get("/api/slots", response_model=list[schemas.SlotOut])
def list_slots(available: bool = True, _claims: dict = Depends(current_claims),
               db: Session = Depends(get_db)):
    query = select(models.Slot).order_by(models.Slot.start_time)
    if available:
        query = query.where(models.Slot.is_booked.is_(False))
    return db.scalars(query).all()


@app.delete("/api/slots/{slot_id}", status_code=204)
def delete_slot(slot_id: int, claims: dict = Depends(require_role("staff")),
                db: Session = Depends(get_db)):
    slot = db.get(models.Slot, slot_id)
    if slot is None or slot.staff_id != int(claims["sub"]):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Slot not found")
    if slot.is_booked:
        raise HTTPException(status.HTTP_409_CONFLICT, "Cancel the booking first")
    db.delete(slot)
    db.commit()


# -------------------------------------------------------------- bookings ---
def _claim_slot(db: Session, slot_id: int) -> None:
    """Atomically mark a slot as booked.

    A conditional UPDATE (… WHERE is_booked = false) is executed by the
    database as a single statement, so two students racing for the same slot
    cannot both succeed: the loser updates zero rows and receives HTTP 409.
    """
    result = db.execute(update(models.Slot)
                        .where(models.Slot.id == slot_id, models.Slot.is_booked.is_(False))
                        .values(is_booked=True))
    if result.rowcount != 1:
        db.rollback()
        if db.get(models.Slot, slot_id) is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Slot not found")
        raise HTTPException(status.HTTP_409_CONFLICT, "Slot already booked")


def _release_slot(db: Session, slot_id: int) -> None:
    db.execute(update(models.Slot).where(models.Slot.id == slot_id).values(is_booked=False))


def _get_owned_booking(db: Session, booking_id: int, claims: dict) -> models.Booking:
    booking = db.get(models.Booking, booking_id)
    if booking is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Booking not found")
    if booking.student_id != int(claims["sub"]):
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Not your booking")
    return booking


def _get_visible_booking(db: Session, booking_id: int, claims: dict) -> models.Booking:
    """Read access: the student who made the booking, or the staff member who owns the slot."""
    booking = db.get(models.Booking, booking_id)
    if booking is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Booking not found")
    uid = int(claims["sub"])
    if booking.student_id == uid:
        return booking
    slot = db.get(models.Slot, booking.slot_id)
    if claims.get("role") == "staff" and slot is not None and slot.staff_id == uid:
        return booking
    raise HTTPException(status.HTTP_403_FORBIDDEN, "Not your booking")


@app.post("/api/bookings", response_model=schemas.BookingOut, status_code=201)
def create_booking(body: schemas.BookingCreate, request: Request,
                   claims: dict = Depends(require_role("student")), db: Session = Depends(get_db)):
    _claim_slot(db, body.slot_id)
    booking = models.Booking(slot_id=body.slot_id, student_id=int(claims["sub"]), notes=body.notes)
    db.add(booking)
    db.commit()
    db.refresh(booking)
    notifier.send_notification(booking.student_id,
                               f"Booking {booking.id} confirmed for slot {booking.slot_id}",
                               request.state.request_id)
    return booking


@app.get("/api/bookings", response_model=list[schemas.BookingOut])
def list_bookings(claims: dict = Depends(current_claims), db: Session = Depends(get_db)):
    uid = int(claims["sub"])
    if claims.get("role") == "staff":
        # Staff see bookings made against their own slots.
        query = (select(models.Booking).join(models.Slot, models.Slot.id == models.Booking.slot_id)
                 .where(models.Slot.staff_id == uid))
    else:
        query = select(models.Booking).where(models.Booking.student_id == uid)
    return db.scalars(query.order_by(models.Booking.id)).all()


@app.get("/api/bookings/{booking_id}", response_model=schemas.BookingOut)
def get_booking(booking_id: int, claims: dict = Depends(current_claims),
                db: Session = Depends(get_db)):
    return _get_visible_booking(db, booking_id, claims)


@app.put("/api/bookings/{booking_id}", response_model=schemas.BookingOut)
def update_booking(booking_id: int, body: schemas.BookingUpdate, request: Request,
                   claims: dict = Depends(current_claims), db: Session = Depends(get_db)):
    booking = _get_owned_booking(db, booking_id, claims)
    if booking.status != "confirmed":
        raise HTTPException(status.HTTP_409_CONFLICT, f"Booking is {booking.status} and cannot be changed")
    if body.slot_id is not None and body.slot_id != booking.slot_id:
        old_slot = booking.slot_id
        _claim_slot(db, body.slot_id)       # take the new slot first ...
        _release_slot(db, old_slot)         # ... then free the old one (same transaction)
        booking.slot_id = body.slot_id
    if body.notes is not None:
        booking.notes = body.notes
    db.commit()
    db.refresh(booking)
    notifier.send_notification(booking.student_id, f"Booking {booking.id} updated",
                               request.state.request_id)
    return booking


@app.delete("/api/bookings/{booking_id}", response_model=schemas.BookingOut)
def cancel_booking(booking_id: int, request: Request, claims: dict = Depends(current_claims),
                   db: Session = Depends(get_db)):
    """Soft cancellation: the record is kept for audit; the slot is released."""
    booking = _get_owned_booking(db, booking_id, claims)
    if booking.status in ("completed", "no_show"):
        raise HTTPException(status.HTTP_409_CONFLICT, f"Booking is {booking.status} and cannot be cancelled")
    if booking.status != "cancelled":
        booking.status = "cancelled"
        _release_slot(db, booking.slot_id)
        db.commit()
        db.refresh(booking)
        notifier.send_notification(booking.student_id, f"Booking {booking.id} cancelled",
                                   request.state.request_id)
    return booking


@app.patch("/api/bookings/{booking_id}/status", response_model=schemas.BookingOut)
def set_booking_status(booking_id: int, body: schemas.BookingStatusUpdate, request: Request,
                       claims: dict = Depends(require_role("staff")), db: Session = Depends(get_db)):
    """Staff record the outcome of an appointment on one of their own slots."""
    booking = db.get(models.Booking, booking_id)
    slot = db.get(models.Slot, booking.slot_id) if booking else None
    if booking is None or slot is None or slot.staff_id != int(claims["sub"]):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Booking not found")
    if booking.status != "confirmed":
        raise HTTPException(status.HTTP_409_CONFLICT, f"Booking is already {booking.status}")
    booking.status = body.status
    db.commit()
    db.refresh(booking)
    notifier.send_notification(booking.student_id, f"Booking {booking.id} marked {booking.status}",
                               request.state.request_id)
    return booking
