import uuid
from datetime import UTC, datetime, timedelta

from App.db.models.customer import Customer
from App.service.customer import CONSENT_MAX_AGE, CONSENT_VERSION, needs_consent

NOW = datetime(2026, 12, 11, 12, 0, tzinfo=UTC)
OLD_VERSION = "old-version"


def customer(*, age: timedelta, version: str = CONSENT_VERSION) -> Customer:
    """Cliente que aceptó la política hace `age`."""
    return Customer(
        name="Ana",
        email="ana@example.com",
        business_id=uuid.UUID(int=1),
        consent_at=NOW - age,
        consent_version=version,
    )


def test_recent_consent_is_still_valid():
    assert needs_consent(customer(age=timedelta(days=1)), NOW) is False


def test_consent_is_valid_one_second_before_the_limit():
    age = CONSENT_MAX_AGE - timedelta(seconds=1)

    assert needs_consent(customer(age=age), NOW) is False


def test_consent_expires_exactly_at_the_limit():
    assert needs_consent(customer(age=CONSENT_MAX_AGE), NOW) is True


def test_old_version_needs_consent_even_if_recent():
    recent = customer(age=timedelta(0), version=OLD_VERSION)

    assert needs_consent(recent, NOW) is True


def test_old_version_and_expired_needs_consent():
    expired = customer(age=CONSENT_MAX_AGE * 2, version=OLD_VERSION)

    assert needs_consent(expired, NOW) is True
