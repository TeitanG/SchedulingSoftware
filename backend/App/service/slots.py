import uuid
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo


@dataclass(frozen=True)
class AvailabilityBlock:
    provider_id: uuid.UUID
    start_time: time
    end_time: time


@dataclass(frozen=True)
class BookedAppointment:
    provider_id: uuid.UUID
    starts_at: datetime
    ends_at: datetime


@dataclass(frozen=True)
class Slot:
    starts_at: datetime
    ends_at: datetime
    provider_id: uuid.UUID


def day_bounds(day: date, timezone: str) -> tuple[datetime, datetime]:
    tz = ZoneInfo(timezone)
    start = datetime.combine(day, time.min, tzinfo=tz)
    end = datetime.combine(day + timedelta(days=1), time.min, tzinfo=tz)

    return start, end


def compute_slots(
    *,
    day: date,
    timezone: str,
    now: datetime,
    duration: int,
    slot_interval: int,
    min_notice: int,
    capacity: int,
    blocks: list[AvailabilityBlock],
    appointments: list[BookedAppointment],
) -> list[Slot]:

    tz = ZoneInfo(timezone)
    length = timedelta(minutes=duration)
    step = timedelta(minutes=slot_interval)
    slots: list[Slot] = []
    earliest = now + timedelta(minutes=min_notice)

    for block in blocks:
        block_start = datetime.combine(day, block.start_time, tzinfo=tz)
        block_end = datetime.combine(day, block.end_time, tzinfo=tz)

        starts_at = block_start

        while starts_at + length <= block_end:
            if starts_at >= earliest:
                slots.append(
                    Slot(
                        starts_at=starts_at,
                        ends_at=starts_at + length,
                        provider_id=block.provider_id,
                    )
                )
            starts_at = starts_at + step

    return slots
