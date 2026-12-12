import re
import secrets
from datetime import UTC, datetime
from enum import Enum
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import phonenumbers

NAME_MAX = 120
ADDRESS_MAX = 255
EMAIL_MAX = 255
PHONE_MAX = 20
TIMEZONE_MAX = 64
DESCRIPTION_MAX = 255
NOTES_MAX = 255
BOOKING_CODE_MAX = 20
CONSENT_VERSION_MAX = 20
PASSWORD_HASH_MAX = 255
PASSWORD_MIN_LENGTH = 8
PASSWORD_MAX_LENGTH = 128
SLUG_MIN_LENGTH = 3
SLUG_MAX_LENGTH = 50
SLUG_PATTERN = r"^[a-z0-9]+(-[a-z0-9]+)*$"
SLOT_DEFAULT = 15
MIN_NOTICE_DEFAULT = 15
BOOKING_WINDOW_DAYS_DEFAULT = 30
BOOKING_WINDOW_DAYS_MAX = 365
MIN_YEAR = 2010
MAX_YEAR = 2100
BOOKING_CODE_ALPHABET = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"


def utc_now() -> datetime:
    return datetime.now(UTC)


def validate_timezone(value: str) -> str:
    try:
        ZoneInfo(value)
    except (ZoneInfoNotFoundError, ValueError):
        raise ValueError(f"Unkown timezone: {value}")
    return value


def normalize_phone(
    value: str,
):
    try:
        parsed = phonenumbers.parse(value, None)
    except phonenumbers.NumberParseException:
        raise ValueError("Use international format, example: +573001234567")
    if not phonenumbers.is_valid_number(parsed):
        raise ValueError("Phone number invalid")
    return phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164)


def empty_to_none(value: str | None) -> str | None:
    if value is None:
        return None
    value = value.strip()
    return value or None


def clean_name(value: str) -> str:
    value = value.strip()
    if not value:
        raise ValueError("Name cannot be empty")
    return value


def normalize_slug(value: object) -> object:
    if not isinstance(value, str):
        return value

    value = value.strip().lower()
    if not re.fullmatch(SLUG_PATTERN, value):
        raise ValueError(
            "Slug can only contain lowercase letters, numbers and single hyphens"
        )
    return value


def validate_year_range(value: datetime) -> datetime:
    if not MIN_YEAR <= value.year <= MAX_YEAR:
        raise ValueError("Date is out of range")
    return value


def generate_booking_code() -> str:
    chars = "".join(secrets.choice(BOOKING_CODE_ALPHABET) for _ in range(6))
    return f"{chars[:3]}-{chars[3:]}"


class AppointmentStatus(str, Enum):
    pending = "pending"
    confirmed = "confirmed"
    completed = "completed"
    canceled = "canceled"


class DaysOfTheWeek(str, Enum):
    monday = "monday"
    tuesday = "tuesday"
    wednesday = "wednesday"
    thursday = "thursday"
    friday = "friday"
    saturday = "saturday"
    sunday = "sunday"


WEEKDAYS = (
    DaysOfTheWeek.monday,
    DaysOfTheWeek.tuesday,
    DaysOfTheWeek.wednesday,
    DaysOfTheWeek.thursday,
    DaysOfTheWeek.friday,
    DaysOfTheWeek.saturday,
    DaysOfTheWeek.sunday,
)


class BusinessType(str, Enum):
    medical = "medical"
    beauty = "beauty"
    logistics = "logistics"
    custom = "custom"


class Currency(str, Enum):
    COP = "COP"
    USD = "USD"
