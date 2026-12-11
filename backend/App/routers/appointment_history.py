import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Query

from App.db.models.appointment_status_history import (
    AppointmentStatusHistory,
    AppointmentStatusHistoryPublic,
)
from App.dependencies.dependencies import (
    AppointmentStatusHistoryServiceDep,
    MemberDep,
    get_current_member,
)

router = APIRouter(
    prefix="/businesses/{business_id}/appointments/{appointment_id}/history",
    tags=["Appointment_Status_History"],
    dependencies=[Depends(get_current_member)],
)


@router.get("/", response_model=list[AppointmentStatusHistoryPublic])
def list_by_appointments(
    service: AppointmentStatusHistoryServiceDep,
    business_id: uuid.UUID,
    appointment_id: uuid.UUID,
    member: MemberDep,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[AppointmentStatusHistory]:
    return service.list_by_appointment(
        business_id=business_id,
        appointment_id=appointment_id,
        member=member,
        offset=offset,
        limit=limit,
    )
