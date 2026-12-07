import uuid
from datetime import datetime

from pydantic import EmailStr, field_validator
from sqlalchemy import CheckConstraint, DateTime, Index, UniqueConstraint, text
from sqlmodel import Field, SQLModel

from .common import (
    ADDRESS_MAX,
    BOOKING_WINDOW_DAYS_DEFAULT,
    BOOKING_WINDOW_DAYS_MAX,
    EMAIL_MAX,
    NAME_MAX,
    PHONE_MAX,
    SLUG_MAX_LENGTH,
    SLUG_MIN_LENGTH,
    SLUG_PATTERN,
    TIMEZONE_MAX,
    BusinessType,
    Currency,
    clean_name,
    empty_to_none,
    normalize_phone,
    normalize_slug,
    utc_now,
    validate_timezone,
)


class BusinessBase(SQLModel):
    name: str = Field(max_length=NAME_MAX)
    business_type: BusinessType
    address: str | None = Field(default=None, max_length=ADDRESS_MAX)
    email: str = Field(max_length=EMAIL_MAX)
    phone_number: str = Field(max_length=PHONE_MAX)
    timezone: str = Field(default="America/Bogota", max_length=TIMEZONE_MAX)
    currency: Currency = Field(default=Currency.COP)
    slug: str = Field(max_length=SLUG_MAX_LENGTH, min_length=SLUG_MIN_LENGTH)
    booking_window_days: int = Field(
        default=BOOKING_WINDOW_DAYS_DEFAULT,
        ge=0,
        le=BOOKING_WINDOW_DAYS_MAX,
        sa_column_kwargs={"server_default": str(BOOKING_WINDOW_DAYS_DEFAULT)},
    )


class Business(BusinessBase, table=True):
    __tablename__ = "businesses"  # type: ignore
    __table_args__ = (
        Index("businesses_email_unique", text("lower(email)"), unique=True),
        CheckConstraint("length(trim(name)) > 0", name="businesses_name_not_blank"),
        UniqueConstraint("slug", name="businesses_slug_unique"),
        CheckConstraint(
            f"slug ~ '{SLUG_PATTERN}' AND length(slug) >= {SLUG_MIN_LENGTH}",
            name="businesses_slug_format",
        ),
        CheckConstraint(
            "booking_window_days >= 0 AND booking_window_days <= 365",
            name="businesses_booking_window_days_range",
        ),
    )

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)

    created_at: datetime = Field(
        default_factory=utc_now, sa_type=DateTime(timezone=True)
    )
    active: bool = Field(default=True)


class BusinessCreate(BusinessBase):
    email: EmailStr

    @field_validator("timezone")
    @classmethod
    def check_timezone(cls, value: str) -> str:
        return validate_timezone(value)

    @field_validator("phone_number")
    @classmethod
    def check_phone_number(cls, value: str) -> str:
        return normalize_phone(value)

    @field_validator("address")
    @classmethod
    def check_address(cls, value: str | None = None) -> str | None:
        return empty_to_none(value)

    @field_validator("name")
    @classmethod
    def check_name(cls, value: str) -> str:
        return clean_name(value)

    @field_validator("slug", mode="before")
    @classmethod
    def check_slug(cls, value: object) -> object:
        return normalize_slug(value)


class BusinessPublic(BusinessBase):
    id: uuid.UUID
    created_at: datetime
    active: bool


class BusinessUpdate(SQLModel):
    name: str | None = Field(default=None, max_length=NAME_MAX)
    business_type: BusinessType | None = Field(default=None)
    address: str | None = Field(default=None, max_length=ADDRESS_MAX)
    email: EmailStr | None = Field(default=None, max_length=EMAIL_MAX)
    phone_number: str | None = Field(default=None, max_length=PHONE_MAX)
    timezone: str | None = Field(default=None, max_length=TIMEZONE_MAX)
    booking_window_days: int | None = Field(
        default=None,
        ge=0,
        le=BOOKING_WINDOW_DAYS_MAX,
    )

    @field_validator("timezone")
    @classmethod
    def check_timezone(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return validate_timezone(value)

    @field_validator(
        "name",
        "business_type",
        "email",
        "phone_number",
        "timezone",
        "booking_window_days",
    )
    @classmethod
    def reject_null(cls, value):
        if value is None:
            raise ValueError("This field cannot be null")
        return value

    @field_validator("phone_number")
    @classmethod
    def check_phone_number(cls, value: str) -> str:
        return normalize_phone(value)

    @field_validator("address")
    @classmethod
    def check_address(cls, value: str | None = None) -> str | None:
        return empty_to_none(value)

    @field_validator("name")
    @classmethod
    def check_name(cls, value: str) -> str:
        return clean_name(value)


class BusinessUpdateActive(SQLModel):
    active: bool


class BusinessUpdateSlug(SQLModel):
    slug: str = Field(min_length=SLUG_MIN_LENGTH, max_length=SLUG_MAX_LENGTH)

    @field_validator("slug", mode="before")
    @classmethod
    def check_slug(cls, value: object) -> object:
        return normalize_slug(value)
