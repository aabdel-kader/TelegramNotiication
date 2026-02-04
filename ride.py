from __future__ import annotations

from datetime import date, time
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field


class RideCreateRequest(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    phone: str = Field(min_length=5, max_length=30)
    email: EmailStr
    pickup_location_id: UUID | str
    destination_location_id: UUID | str
    ride_date: date
    ride_time: time
    passengers: int = Field(gt=0, le=20)
    payment_method: str = Field(pattern="^(cash|online)$")
    notes: str | None = Field(default=None, max_length=700)


class RideUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    phone: str | None = Field(default=None, min_length=5, max_length=30)
    email: EmailStr | None = None
    pickup_location_id: UUID | None = None
    destination_location_id: UUID | None = None
    ride_date: date | None = None
    ride_time: time | None = None
    passengers: int | None = Field(default=None, gt=0, le=20)
    payment_method: str | None = Field(default=None, pattern="^(cash|online)$")
    status: str | None = None
    notes: str | None = Field(default=None, max_length=700)


class RideResponse(BaseModel):
    id: UUID
    name: str
    phone: str
    email: str
    pickup_location: str
    destination_location: str
    ride_date: date
    ride_time: time
    passengers: int
    payment_method: str
    status: str
    notes: str | None = None


class RideNotification(BaseModel):
    ride_id: UUID
    name: str
    phone: str
    email: str
    pickup_location: str
    destination_location: str
    ride_date: date
    ride_time: time
    passengers: int
    payment_method: str
    notes: str | None = None
