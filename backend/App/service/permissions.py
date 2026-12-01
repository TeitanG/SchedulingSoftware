import uuid

from App.db.models.business_members import BusinessMembers
from App.service.errors import response_403


def check_appointment_access(member: BusinessMembers, provider_id: uuid.UUID) -> None:
    is_own_appointment = provider_id == member.id

    if not (member.is_admin or is_own_appointment):
        raise response_403("Not allowed")
