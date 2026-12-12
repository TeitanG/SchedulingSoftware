import uuid
from datetime import timedelta
from typing import NoReturn
from zoneinfo import ZoneInfo

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError

from App.db.models.appointment import (
    Appointment,
    AppointmentCreate,
    AppointmentNotesUpdate,
    AppointmentStatusUpdate,
)
from App.db.models.appointment_status_history import AppointmentStatusHistory
from App.db.models.business_members import BusinessMembers
from App.db.models.common import (
    WEEKDAYS,
    AppointmentStatus,
    generate_booking_code,
    utc_now,
)
from App.repositories.appointment import AppointmentRepository
from App.repositories.availability import AvailabilityRepository
from App.repositories.business import BusinessRepository
from App.repositories.business_member import BusinessMemberRepository
from App.repositories.customer import CustomerRepository
from App.repositories.provider_service import ProviderServiceRepository
from App.repositories.service import ServiceRepository
from App.service.errors import (
    conflict_message,
    response_404,
    response_409_inactive,
    response_409_is_provider,
    response_409_overlapping,
    response_409_start_time,
)
from App.service.permissions import check_appointment_access

UNIQUE_MESSAGES = {
    "appointments_booking_code_unique": "Could not generate the booking code, try again",
}

ALLOWED_TRANSITIONS: dict[AppointmentStatus, set[AppointmentStatus]] = {
    AppointmentStatus.pending: {
        AppointmentStatus.confirmed,
        AppointmentStatus.canceled,
    },
    AppointmentStatus.confirmed: {
        AppointmentStatus.completed,
        AppointmentStatus.canceled,
    },
    AppointmentStatus.completed: set(),
    AppointmentStatus.canceled: set(),
}


class AppointmentService:
    def __init__(
        self,
        appointments_repo: AppointmentRepository,
        members_repo: BusinessMemberRepository,
        services_repo: ServiceRepository,
        providers_services_repo: ProviderServiceRepository,
        availabilities_repo: AvailabilityRepository,
        business_repo: BusinessRepository,
        customers_repo: CustomerRepository,
    ):
        self.repo = appointments_repo
        self.members_repo = members_repo
        self.services_repo = services_repo
        self.providers_services_repo = providers_services_repo
        self.availabilities_repo = availabilities_repo
        self.business_repo = business_repo
        self.customers_repo = customers_repo

    def _raise_if_conflict(self, error: IntegrityError) -> NoReturn:
        message = conflict_message(error, UNIQUE_MESSAGES)
        if message is None:
            raise error
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail={"Error": message}
        )

    def create(
        self, business_id: uuid.UUID, data: AppointmentCreate, member: BusinessMembers
    ) -> Appointment:
        business = self.business_repo.get(business_id)

        if not business:
            raise response_404("Business")

        if not business.active:
            raise response_409_inactive("Business")

        check_appointment_access(member=member, provider_id=data.provider_id)

        blocked_provider = self.members_repo.lock_provider(data.provider_id)

        if not blocked_provider or blocked_provider.business_id != business_id:
            raise response_404("Provider")

        if not blocked_provider.is_provider:
            raise response_409_is_provider()

        if not blocked_provider.active:
            raise response_409_inactive("Provider")

        service = self.services_repo.get(data.service_id)

        if not service or service.business_id != business_id:
            raise response_404("Service")

        if not service.active:
            raise response_409_inactive("Service")

        provider_service = self.providers_services_repo.get(
            member_id=blocked_provider.id, service_id=service.id
        )

        if not provider_service:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail={"Error": "The Provider does not have this service"},
            )

        client = self.customers_repo.get(data.client_id)

        if not client or client.business_id != business_id:
            raise response_404("Client")

        if not client.active:
            raise response_409_inactive("Client")

        ends_at = data.starts_at + timedelta(minutes=service.duration)

        if ends_at <= data.starts_at:
            raise response_409_start_time()

        tz = ZoneInfo(business.timezone)
        local_start = data.starts_at.astimezone(tz)
        local_end = ends_at.astimezone(tz)

        if local_start < utc_now():
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail={"Error": "Appointment cannot be scheduled in the past"},
            )

        if local_start.date() != local_end.date():
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail={"Error": "Appointment cannot cross midnight"},
            )

        local_day = WEEKDAYS[local_start.weekday()]
        start_time = local_start.time()
        end_time = local_end.time()

        blocks = self.availabilities_repo.list_active_by_member_and_day(
            member_id=blocked_provider.id,
            day=local_day,
        )
        if not any(
            block.start_time <= start_time and end_time <= block.end_time
            for block in blocks
        ):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail={"Error": "Provider is not available at that time"},
            )

        overlapping = self.repo.count_overlapping(
            blocked_provider.id, local_start, local_end
        )

        if overlapping >= service.capacity:
            raise response_409_overlapping()

        appointment = Appointment(
            **data.model_dump(), ends_at=ends_at, booking_code=generate_booking_code()
        )
        history = AppointmentStatusHistory(
            appointment_id=appointment.id,
            old_status=None,
            new_status=AppointmentStatus.pending,
            changed_by=member.user_id,
        )

        try:
            return self.repo.add_with_history(appointment, history)
        except IntegrityError as error:
            self._raise_if_conflict(error)

    def get(
        self, business_id: uuid.UUID, appointment_id: uuid.UUID, member: BusinessMembers
    ) -> Appointment:

        appointment = self.repo.get_by_business(
            appointment_id=appointment_id, business_id=business_id
        )
        if appointment is None:
            raise response_404("Appointment")

        check_appointment_access(member=member, provider_id=appointment.provider_id)

        return appointment

    def list_by_business(
        self,
        business_id: uuid.UUID,
        *,
        member: BusinessMembers,
        appointment_status: AppointmentStatus | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> list[Appointment]:
        business = self.business_repo.get(business_id)

        if business is None:
            raise response_404("Business")

        provider_id = None if member.is_admin else member.id

        return self.repo.list_by_business(
            business_id=business_id,
            provider_id=provider_id,
            status=appointment_status,
            limit=limit,
            offset=offset,
        )

    def update_status(
        self,
        business_id: uuid.UUID,
        appointment_id: uuid.UUID,
        data: AppointmentStatusUpdate,
        member: BusinessMembers,
    ) -> Appointment:

        appointment = self.get(
            business_id=business_id, appointment_id=appointment_id, member=member
        )

        current = appointment.status
        new = data.status
        if new not in ALLOWED_TRANSITIONS[current]:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail={
                    "Error": f"Cannot change status from {current.value} to {new.value}"
                },
            )
        history = AppointmentStatusHistory(
            appointment_id=appointment.id,
            old_status=current,
            new_status=new,
            changed_by=member.user_id,
        )
        return self.repo.update_status(appointment, history)

    def update_notes(
        self,
        business_id: uuid.UUID,
        appointment_id: uuid.UUID,
        data: AppointmentNotesUpdate,
        member: BusinessMembers,
    ) -> Appointment:
        appointment = self.get(
            business_id=business_id, appointment_id=appointment_id, member=member
        )

        return self.repo.update_notes(appointment, data.notes)
