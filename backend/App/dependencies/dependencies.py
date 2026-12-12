import uuid
from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlmodel import Session

from App.db.engine import get_session
from App.db.models.business_members import BusinessMembers
from App.db.models.user import User
from App.repositories.appointment import SQLAppointmentRepository
from App.repositories.appointment_history import SQLAppointmentStatusHistoryRepository
from App.repositories.availability import SQLAvailabilityRepository
from App.repositories.business import SQLBusinessRepository
from App.repositories.business_member import SQLBusinessMembersRepository
from App.repositories.customer import SQLCustomerRepository
from App.repositories.provider_service import SQLProviderServiceRepository
from App.repositories.service import SQLServiceRepository
from App.repositories.user import SQLUserRepository
from App.service.appointment import AppointmentService
from App.service.appointment_history import AppointmentStatusHistoryService
from App.service.auth import AuthService
from App.service.availability import AvailabilityService
from App.service.booking import BookingService
from App.service.business import BusinessService
from App.service.business_member import BusinessMemberService
from App.service.customer import CustomerService
from App.service.errors import response_401_token, response_403
from App.service.service import CatalogService
from App.service.service_provider import ServiceProviderService
from App.service.user import UserService

SessionDep = Annotated[Session, Depends(get_session)]
bearer_scheme = HTTPBearer(auto_error=False)


def get_user_service(session: SessionDep) -> UserService:
    return UserService(
        SQLUserRepository(session), SQLBusinessMembersRepository(session)
    )


UserServiceDep = Annotated[UserService, Depends(get_user_service)]


def get_business_service(session: SessionDep) -> BusinessService:
    return BusinessService(SQLBusinessRepository(session))


BusinessServiceDep = Annotated[BusinessService, Depends(get_business_service)]


def get_business_member_service(session: SessionDep) -> BusinessMemberService:
    return BusinessMemberService(
        SQLBusinessMembersRepository(session),
        SQLUserRepository(session),
        SQLBusinessRepository(session),
    )


BusinessMemberServiceDep = Annotated[
    BusinessMemberService, Depends(get_business_member_service)
]


def get_service_service(session: SessionDep) -> CatalogService:
    return CatalogService(
        SQLServiceRepository(session),
        SQLBusinessRepository(session),
    )


ServiceServiceDep = Annotated[CatalogService, Depends(get_service_service)]


def get_provider_service(session: SessionDep) -> ServiceProviderService:
    return ServiceProviderService(
        SQLProviderServiceRepository(session),
        SQLServiceRepository(session),
        SQLBusinessMembersRepository(session),
    )


ProviderServiceDep = Annotated[ServiceProviderService, Depends(get_provider_service)]


def get_availability_service(session: SessionDep) -> AvailabilityService:
    return AvailabilityService(
        SQLAvailabilityRepository(session),
        SQLBusinessMembersRepository(session),
    )


AvailabilityServiceDep = Annotated[
    AvailabilityService, Depends(get_availability_service)
]


def get_customer_service(session: SessionDep) -> CustomerService:
    return CustomerService(
        SQLCustomerRepository(session), SQLBusinessRepository(session)
    )


CustomerServiceDep = Annotated[CustomerService, Depends(get_customer_service)]


def get_appointment_service(session: SessionDep) -> AppointmentService:
    return AppointmentService(
        SQLAppointmentRepository(session),
        SQLBusinessMembersRepository(session),
        SQLServiceRepository(session),
        SQLProviderServiceRepository(session),
        SQLAvailabilityRepository(session),
        SQLBusinessRepository(session),
        SQLCustomerRepository(session),
    )


AppointmentServiceDep = Annotated[AppointmentService, Depends(get_appointment_service)]


def get_appointment_history_service(
    session: SessionDep,
) -> AppointmentStatusHistoryService:
    return AppointmentStatusHistoryService(
        SQLAppointmentStatusHistoryRepository(session),
        SQLAppointmentRepository(session),
    )


AppointmentStatusHistoryServiceDep = Annotated[
    AppointmentStatusHistoryService, Depends(get_appointment_history_service)
]


def get_auth_service(session: SessionDep) -> AuthService:
    return AuthService(SQLUserRepository(session))


AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]


def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
    service: AuthServiceDep,
) -> User:
    if credentials is None:
        raise response_401_token()
    return service.get_current_user(credentials.credentials)


CurrentUserDep = Annotated[User, Depends(get_current_user)]


def get_current_member(
    business_id: uuid.UUID,
    current_user: CurrentUserDep,
    service: BusinessMemberServiceDep,
) -> BusinessMembers:
    return service.require_member(business_id=business_id, user_id=current_user.id)


MemberDep = Annotated[BusinessMembers, Depends(get_current_member)]


def get_admin(member: MemberDep) -> BusinessMembers:
    if not member.is_admin:
        raise response_403("Not allowed")
    return member


AdminDep = Annotated[BusinessMembers, Depends(get_admin)]


def get_owner(member: MemberDep) -> BusinessMembers:
    if not member.is_owner:
        raise response_403("Not allowed")

    return member


OwnerDep = Annotated[BusinessMembers, Depends(get_owner)]


def get_self_or_admin(member: MemberDep, member_id: uuid.UUID) -> BusinessMembers:

    is_self = member.id == member_id

    if not (is_self or member.is_admin):
        raise response_403("Not allowed")

    return member


ProviderOrAdminDep = Annotated[BusinessMembers, Depends(get_self_or_admin)]


def get_platform_admin(user: CurrentUserDep) -> User:
    if not user.is_platform_admin:
        raise response_403("Not allowed")
    return user


PlatformAdminDep = Annotated[User, Depends(get_platform_admin)]


def get_self(user_id: uuid.UUID, current_user: CurrentUserDep) -> User:
    if current_user.id != user_id:
        raise response_403("Not allowed")
    return current_user


SelfDep = Annotated[User, Depends(get_self)]


def get_self_or_platform_admin(
    user_id: uuid.UUID, current_user: CurrentUserDep
) -> User:
    if current_user.id != user_id and not current_user.is_platform_admin:
        raise response_403("Not allowed")
    return current_user


SelfOrPlatformAdminDep = Annotated[User, Depends(get_self_or_platform_admin)]


def get_booking_service(session: SessionDep) -> BookingService:
    return BookingService(
        SQLBusinessRepository(session),
        SQLServiceRepository(session),
        SQLProviderServiceRepository(session),
        SQLAvailabilityRepository(session),
        SQLAppointmentRepository(session),
        get_customer_service(session),
        SQLBusinessMembersRepository(session),
    )


BookingServiceDep = Annotated[BookingService, Depends(get_booking_service)]
