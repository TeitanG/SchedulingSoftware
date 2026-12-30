import uuid
from datetime import date
from typing import Annotated

from fastapi import APIRouter, Query, status

from App.db.models.booking import (
    BookingAppointmentCreate,
    BookingAppointmentPublic,
    BookingBusinessPublic,
    BookingProviderPublic,
    BookingServicePublic,
    BookingSlotPublic,
)
from App.db.models.business import Business
from App.db.models.service import Service
from App.dependencies.dependencies import (
    BookingServiceDep,
    CurrentUserDep,
)

router = APIRouter(prefix="/book/{slug}", tags=["Booking"])


@router.get("", response_model=BookingBusinessPublic)
def get_booking_business(service: BookingServiceDep, slug: str) -> Business:
    return service.get_business(slug)


@router.get("/services", response_model=list[BookingServicePublic])
def get_booking_services(
    service: BookingServiceDep,
    slug: str,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[Service]:
    return list(service.get_services(slug=slug, limit=limit, offset=offset))


@router.get(
    "/services/{service_id}/providers", response_model=list[BookingProviderPublic]
)
def get_booking_providers(
    service: BookingServiceDep,
    slug: str,
    service_id: uuid.UUID,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[BookingProviderPublic]:
    return service.get_providers(
        slug=slug, service_id=service_id, limit=limit, offset=offset
    )


@router.get("/slots", response_model=list[BookingSlotPublic])
def get_booking_slots(
    service: BookingServiceDep,
    slug: str,
    service_id: uuid.UUID,
    day: Annotated[date, Query(alias="date")],
    provider_id: uuid.UUID | None = None,
) -> list[BookingSlotPublic]:
    return service.get_slots(
        slug, service_id=service_id, day=day, provider_id=provider_id
    )


@router.post(
    "/appointments",
    response_model=BookingAppointmentPublic,
    status_code=status.HTTP_201_CREATED,
)
def create_booking_appointment(
    service: BookingServiceDep,
    slug: str,
    user: CurrentUserDep,
    data: BookingAppointmentCreate,
) -> BookingAppointmentPublic:
    return service.create_appointment(slug, user, data)


@router.get("/days", response_model=list[date])
def get_booking_days(
    service: BookingServiceDep,
    slug: str,
    service_id: uuid.UUID,
    provider_id: uuid.UUID | None = None,
) -> list[date]:
    return service.get_available_days(
        slug, service_id=service_id, provider_id=provider_id
    )


@router.get("/consent")
def get_consent(service: BookingServiceDep, slug: str, user: CurrentUserDep) -> bool:
    return service.is_consent_required(slug=slug, user=user)
