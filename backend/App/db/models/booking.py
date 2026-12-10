import uuid

from pydantic import AwareDatetime
from sqlmodel import SQLModel

from App.db.models.common import BusinessType, Currency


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
