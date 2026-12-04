import uuid

from App.db.models.booking import BookingProviderPublic
from App.db.models.business import Business
from App.db.models.service import Service
from App.repositories.business import BusinessRepository
from App.repositories.provider_service import ProviderServiceRepository
from App.repositories.service_repository import ServiceRepository
from App.service.errors import response_404


class BookingService:
    def __init__(
        self,
        business_repo: BusinessRepository,
        service_repo: ServiceRepository,
        provider_repo: ProviderServiceRepository,
    ):
        self.business_repo = business_repo
        self.service_repo = service_repo
        self.provider_repo = provider_repo

    def get_business(self, slug: str) -> Business:
        business = self.business_repo.get_by_slug(slug.lower())

        if business is None or not business.active:
            raise response_404("Business")

        return business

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
        business = self.get_business(slug)

        service = self.service_repo.get(service_id)

        if service is None or service.business_id != business.id or not service.active:
            raise response_404("Service")

        providers = self.provider_repo.list_active_providers(
            service_id=service.id, limit=limit, offset=offset
        )

        return [
            BookingProviderPublic(id=member_id, name=name)
            for member_id, name in providers
        ]
