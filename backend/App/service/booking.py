import uuid
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from App.db.models.booking import BookingProviderPublic, BookingSlotPublic
from App.db.models.business import Business
from App.db.models.common import DaysOfTheWeek
from App.db.models.service import Service
from App.repositories.appointment import AppointmentRepository
from App.repositories.availability import AvailabilityRepository
from App.repositories.business import BusinessRepository
from App.repositories.provider_service import ProviderServiceRepository
from App.repositories.service import ServiceRepository
from App.service.errors import response_404, response_422
from App.service.slots import (
    AvailabilityBlock,
    BookedAppointment,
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
    ):
        self.business_repo = business_repo
        self.service_repo = service_repo
        self.provider_repo = provider_repo
        self.availability_repo = availability_repo
        self.appointment_repo = appointment_repo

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
