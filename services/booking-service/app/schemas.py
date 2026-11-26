from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class SlotCreate(BaseModel):
    start_time: datetime
    end_time: datetime
    location: str = Field(min_length=2, max_length=120)

    @model_validator(mode="after")
    def end_after_start(self):
        if self.end_time <= self.start_time:
            raise ValueError("end_time must be after start_time")
        return self


class SlotOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    staff_id: int
    start_time: datetime
    end_time: datetime
    location: str
    is_booked: bool


class BookingCreate(BaseModel):
    slot_id: int = Field(gt=0)
    notes: str = Field(default="", max_length=500)


class BookingUpdate(BaseModel):
    slot_id: int | None = Field(default=None, gt=0)   # reschedule
    notes: str | None = Field(default=None, max_length=500)


class BookingStatusUpdate(BaseModel):
    # Appointment lifecycle: confirmed -> completed | no_show (by staff),
    # confirmed -> cancelled (by the student, via DELETE).
    status: Literal["completed", "no_show"]


class BookingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    slot_id: int
    student_id: int
    status: str
    notes: str
    created_at: datetime
    updated_at: datetime
