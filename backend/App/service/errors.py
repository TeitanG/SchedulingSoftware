import psycopg
from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError


def conflict_message(error: IntegrityError, UNIQUE_MESSAGES: dict) -> str | None:
    original = error.orig
    if not isinstance(original, psycopg.Error):
        return None
    constraint = original.diag.constraint_name
    if constraint is None:
        return None
    return UNIQUE_MESSAGES.get(constraint)


def response_404(type_of_missing: str):
    return HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail={"Error": f"{type_of_missing} not found"},
    )


def response_409_inactive(type_of_inactive: str):
    return HTTPException(
        status_code=status.HTTP_409_CONFLICT,
        detail={"Error": f"{type_of_inactive} not active"},
    )


def response_401_login():
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail={"Error": "Incorrect email or password"},
        headers={"WWW-Authenticate": "Bearer"},
    )


def response_403(message: str):
    return HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail={"Error": message},
    )


def response_401_token():
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail={"Error": "Could not validate credentials"},
        headers={"WWW-Authenticate": "Bearer"},
    )


def response_409_owner_admin():
    return HTTPException(
        status_code=status.HTTP_409_CONFLICT,
        detail={"Error": "An owner must be an admin"},
    )


def response_409_inactive_owner():
    return HTTPException(
        status_code=status.HTTP_409_CONFLICT,
        detail={"Error": "The owner cannot be deactivated"},
    )


def response_409_self_deactivation():
    return HTTPException(
        status_code=status.HTTP_409_CONFLICT,
        detail={"Error": "You cannot deactivate yourself"},
    )


def response_409_active_business_owner():
    return HTTPException(
        status_code=status.HTTP_409_CONFLICT,
        detail={"Error": "Owner of an active business cannot be deactivated"},
    )


def response_422(message: str):
    return HTTPException(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail={"Error": message}
    )


def response_409_consent():
    return HTTPException(
        status_code=status.HTTP_409_CONFLICT,
        detail={"Error": "Consent is mandatory to schedule"},
    )


def response_409_slot():
    return HTTPException(
        status_code=status.HTTP_409_CONFLICT,
        detail={"Error": "This time is not available"},
    )


def response_409_start_time():
    return HTTPException(
        status_code=status.HTTP_409_CONFLICT,
        detail={"Error": "Start time must be before end time"},
    )


def response_409_overlapping():
    return HTTPException(
        status_code=status.HTTP_409_CONFLICT,
        detail={"Error": "No capacity available"},
    )


def response_409_is_provider():
    return HTTPException(
        status_code=status.HTTP_409_CONFLICT,
        detail={"Error": "The role is not provider"},
    )
