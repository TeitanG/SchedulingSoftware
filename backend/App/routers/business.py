import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from App.db.models.business import (
    Business,
    BusinessCreate,
    BusinessPublic,
    BusinessUpdate,
    BusinessUpdateActive,
    BusinessUpdateSlug,
)
from App.dependencies.dependencies import (
    BusinessServiceDep,
    CurrentUserDep,
    get_admin,
    get_current_member,
    get_owner,
    get_platform_admin,
)

router = APIRouter(
    prefix="/businesses",
    tags=["Businesses"],
)


@router.post("/", response_model=BusinessPublic, status_code=status.HTTP_201_CREATED)
def create_business(
    data: BusinessCreate, service: BusinessServiceDep, current_user: CurrentUserDep
) -> Business:
    return service.create(data, owner_user_id=current_user.id)


@router.get(
    "/", response_model=list[BusinessPublic], dependencies=[Depends(get_platform_admin)]
)
def list_businesses(
    service: BusinessServiceDep,
    active: bool | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[Business]:
    return service.list_all(active=active, limit=limit, offset=offset)


@router.get(
    "/{business_id}",
    response_model=BusinessPublic,
    dependencies=[Depends(get_current_member)],
)
def get_business(business_id: uuid.UUID, service: BusinessServiceDep) -> Business:
    return service.get(business_id)


@router.patch(
    "/{business_id}", response_model=BusinessPublic, dependencies=[Depends(get_admin)]
)
def update_business(
    business_id: uuid.UUID, data: BusinessUpdate, service: BusinessServiceDep
) -> Business:
    return service.update(business_id, data)


@router.patch(
    "/{business_id}/active",
    response_model=BusinessPublic,
    dependencies=[Depends(get_platform_admin)],
)
def update_business_active_status(
    business_id: uuid.UUID, service: BusinessServiceDep, data: BusinessUpdateActive
) -> Business:
    return service.set_active(business_id, active=data.active)


@router.patch(
    "/{business_id}/slug",
    response_model=BusinessPublic,
    dependencies=[Depends(get_owner)],
)
def update_business_slug(
    business_id: uuid.UUID, service: BusinessServiceDep, data: BusinessUpdateSlug
) -> Business:
    return service.change_slug(business_id, data)
