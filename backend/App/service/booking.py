import uuid
from datetime import date, datetime, timedelta
from typing import NoReturn
from zoneinfo import ZoneInfo

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError

from App.db.models.appointment import Appointment
from App.db.models.appointment_status_history import AppointmentStatusHistory
from App.db.models.booking import (
    BookingAppointmentCreate,
    BookingAppointmentPublic,
    BookingProviderPublic,
    BookingSlotPublic,
)
from App.db.models.business import Business
from App.db.models.common import AppointmentStatus, DaysOfTheWeek, generate_booking_code
from App.db.models.service import Service
from App.db.models.user import User
from App.repositories.appointment import AppointmentRepository
from App.repositories.availability import AvailabilityRepository
from App.repositories.business import BusinessRepository
from App.repositories.business_member import BusinessMemberRepository
from App.repositories.provider_service import ProviderServiceRepository
from App.repositories.service import ServiceRepository
from App.service.appointment import UNIQUE_MESSAGES
from App.service.customer import CustomerService
from App.service.errors import (
    conflict_message,
    response_404,
    response_409_inactive,
    response_409_is_provider,
    response_409_overlapping,
    response_409_slot,
    response_409_start_time,
    response_422,
)
from App.service.slots import (
    AvailabilityBlock,
    BookedAppointment,
    compute_available_days,
    compute_slots,
    day_bounds,
)


class BookingService:
    def __init__(
        self,
        business_repo: BusinessRepository,
        service_repo: ServiceRepository,
        provider_repo: ProviderServiceRepository,
        availability_repo: AvailabilityRepository,
        appointment_repo: AppointmentRepository,
        customer_service: CustomerService,
        business_member_repo: BusinessMemberRepository,
    ):
        self.business_repo = business_repo
        self.service_repo = service_repo
        self.provider_repo = provider_repo
        self.availability_repo = availability_repo
        self.appointment_repo = appointment_repo
        self.customer_service = customer_service
        self.business_member_repo = business_member_repo

    def _raise_if_conflict(self, error: IntegrityError) -> NoReturn:
        message = conflict_message(error, UNIQUE_MESSAGES)
        if message is None:
            raise error
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail={"Error": message}
        )

    def get_business(self, slug: str) -> Business:
        business = self.business_repo.get_by_slug(slug.lower())

        if business is None or not business.active:
            raise response_404("Business")

        return business

    def _get_active_service(
        self, slug: str, service_id: uuid.UUID
    ) -> tuple[Business, Service]:

        business = self.get_business(slug)

        service = self.service_repo.get(service_id)

        if service is None or service.business_id != business.id or not service.active:
            raise response_404("Service")

        return business, service

    def get_services(
        self, slug: str, *, limit: int = 50, offset: int = 0
    ) -> list[Service]:
        business = self.get_business(slug)

        return self.service_repo.list_by_business(
            business_id=business.id, active=True, limit=limit, offset=offset
        )

    def get_providers(
        self, slug: str, *, service_id: uuid.UUID, limit: int = 50, offset: int = 0
    ) -> list[BookingProviderPublic]:
        _, service = self._get_active_service(slug, service_id)

        providers = self.provider_repo.list_active_providers(
            service_id=service.id, limit=limit, offset=offset
        )

        return [
            BookingProviderPublic(id=member_id, name=name)
            for member_id, name in providers
        ]

    def get_slots(
        self,
        slug: str,
        *,
        service_id: uuid.UUID,
        day: date,
        provider_id: uuid.UUID | None = None,
    ) -> list[BookingSlotPublic]:

        business, service = self._get_active_service(slug, service_id)

        now = datetime.now(ZoneInfo(business.timezone))

        today = now.date()

        last_day = today + timedelta(days=business.booking_window_days)

        if day < today:
            raise response_422("Date is in the past")
        if day > last_day:
            raise response_422("Date is beyond the booking window")

        providers = self.provider_repo.list_all_providers(service.id)

        names = dict(providers)

        if provider_id is None:
            provider_ids = list(names)
        else:
            if provider_id not in names:
                raise response_404("Provider")
            provider_ids = [provider_id]

        if not provider_ids:
            return []

        weekday = list(DaysOfTheWeek)[day.weekday()]

        availability = self.availability_repo.list_active_by_members_and_day(
            provider_ids, weekday
        )

        blocks = [
            AvailabilityBlock(
                provider_id=a.member_id,
                start_time=a.start_time,
                end_time=a.end_time,
            )
            for a in availability
        ]

        day_start, day_end = day_bounds(day, business.timezone)

        appointments = self.appointment_repo.list_active_by_providers_between(
            provider_ids, day_start=day_start, day_end=day_end
        )

        booked = [
            BookedAppointment(
                provider_id=appt.provider_id,
                starts_at=appt.starts_at,
                ends_at=appt.ends_at,
            )
            for appt in appointments
        ]

        slots = compute_slots(
            day=day,
            timezone=business.timezone,
            now=now,
            duration=service.duration,
            slot_interval=service.slot_interval,
            min_notice=service.min_notice,
            capacity=service.capacity,
            blocks=blocks,
            appointments=booked,
        )

        return [
            BookingSlotPublic(
                starts_at=slot.starts_at,
                ends_at=slot.ends_at,
                provider_id=slot.provider_id,
                provider_name=names[slot.provider_id],
            )
            for slot in slots
        ]

    def create_appointment(
        self, slug: str, user: User, data: BookingAppointmentCreate
    ) -> BookingAppointmentPublic:

        business, service = self._get_active_service(slug, data.service_id)

        local_start = data.starts_at.astimezone(ZoneInfo(business.timezone))

        day = local_start.date()

        slots = self.get_slots(
            slug, service_id=service.id, day=day, provider_id=data.provider_id
        )

        slot = next((s for s in slots if s.starts_at == data.starts_at), None)

        if slot is None:
            raise response_409_slot()

        customer = self.customer_service.get_or_create_customer(
            business_id=business.id, user=user, consent=data.consent
        )

        blocked_provider = self.business_member_repo.lock_provider(data.provider_id)

        if not blocked_provider or blocked_provider.business_id != business.id:
            raise response_404("Provider")

        if not blocked_provider.active:
            raise response_409_inactive("Provider")

        if not blocked_provider.is_provider:
            raise response_409_is_provider()

        ends_at = data.starts_at + timedelta(minutes=service.duration)

        if ends_at <= data.starts_at:
            raise response_409_start_time()

        overlapping = self.appointment_repo.count_overlapping(
            data.provider_id, starts_at=data.starts_at, ends_at=ends_at
        )

        if overlapping >= service.capacity:
            raise response_409_overlapping()

        appointment = Appointment(
            **data.model_dump(exclude={"consent"}),
            ends_at=ends_at,
            booking_code=generate_booking_code(),
            client_id=customer.id,
        )

        history = AppointmentStatusHistory(
            appointment_id=appointment.id,
            old_status=None,
            new_status=AppointmentStatus.pending,
            changed_by=user.id,
        )

        try:
            appointment = self.appointment_repo.add_with_history(appointment, history)
        except IntegrityError as error:
            self._raise_if_conflict(error)

        return BookingAppointmentPublic(
            booking_code=appointment.booking_code,
            starts_at=slot.starts_at,
            ends_at=slot.ends_at,
            provider_name=slot.provider_name,
            service_name=service.name,
            status=appointment.status,
            notes=appointment.notes,
        )

    def get_available_days(
        self,
        slug: str,
        *,
        service_id: uuid.UUID,
        provider_id: uuid.UUID | None = None,
    ) -> list[date]:

        business, service = self._get_active_service(slug, service_id)

        providers = self.provider_repo.list_all_providers(service.id)

        names = dict(providers)

        now = datetime.now(ZoneInfo(business.timezone))
        today = now.date()
        last_day = today + timedelta(days=business.booking_window_days)

        if provider_id is None:
            provider_ids = list(names)
        else:
            if provider_id not in names:
                raise response_404("Provider")
            provider_ids = [provider_id]

        if not provider_ids:
            return []

        availability = self.availability_repo.list_active_by_members(provider_ids)

        blocks_by_weekday: dict[int, list[AvailabilityBlock]] = {}

        for a in availability:
            weekday = list(DaysOfTheWeek).index(a.day)
            blocks_by_weekday.setdefault(weekday, []).append(
                AvailabilityBlock(
                    provider_id=a.member_id,
                    start_time=a.start_time,
                    end_time=a.end_time,
                )
            )
        range_start, _ = day_bounds(today, business.timezone)
        _, range_end = day_bounds(last_day, business.timezone)

        appointments = self.appointment_repo.list_active_by_providers_between(
            provider_ids, day_start=range_start, day_end=range_end
        )

        booked = [
            BookedAppointment(
                provider_id=appt.provider_id,
                starts_at=appt.starts_at,
                ends_at=appt.ends_at,
            )
            for appt in appointments
        ]

        return compute_available_days(
            first_day=today,
            last_day=last_day,
            duration=service.duration,
            slot_interval=service.slot_interval,
            min_notice=service.min_notice,
            capacity=service.capacity,
            blocks_by_weekday=blocks_by_weekday,
            appointments=booked,
            timezone=business.timezone,
            now=now,
        )

    def is_consent_required(self, *, slug: str, user: User) -> bool:
        business = self.get_business(slug)

        return self.customer_service.is_consent_required(
            business_id=business.id, user_id=user.id
        )
