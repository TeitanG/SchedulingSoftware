import uuid
from datetime import datetime

from pydantic import AwareDatetime, Field, field_validator
from sqlmodel import SQLModel

from App.db.models.common import (
    NOTES_MAX,
    AppointmentStatus,
    BusinessType,
    Currency,
    empty_to_none,
    validate_year_range,
)


class BookingBusinessPublic(SQLModel):
    name: str
    business_type: BusinessType
    address: str | None
    timezone: str
    phone_number: str
    currency: Currency
    slug: str
    booking_window_days: int


class BookingServicePublic(SQLModel):
    id: uuid.UUID
    name: str
    description: str | None
    price_amount: int
    duration: int


class BookingProviderPublic(SQLModel):
    id: uuid.UUID
    name: str


class BookingSlotPublic(SQLModel):
    starts_at: AwareDatetime
    ends_at: AwareDatetime
    provider_id: uuid.UUID
    provider_name: str


class BookingAppointmentPublic(SQLModel):
    booking_code: str
    starts_at: AwareDatetime
    provider_name: str
    service_name: str
    ends_at: AwareDatetime
    status: AppointmentStatus
    notes: str | None


class BookingAppointmentCreate(SQLModel):
    provider_id: uuid.UUID
    service_id: uuid.UUID
    starts_at: AwareDatetime
    notes: str | None = Field(default=None, max_length=NOTES_MAX)
    consent: bool = False

    @field_validator("notes")
    @classmethod
    def check_note(cls, value: str | None) -> str | None:
        return empty_to_none(value)

    @field_validator("starts_at")
    @classmethod
    def check_starts_at(cls, value: datetime) -> datetime:
        return validate_year_range(value)
