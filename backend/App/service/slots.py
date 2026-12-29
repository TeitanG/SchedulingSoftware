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
            ends_at = starts_at + length
            count = 0

            for appointment in appointments:
                if (
                    appointment.provider_id == block.provider_id
                    and appointment.starts_at < ends_at
                    and appointment.ends_at > starts_at
                ):
                    count += 1
            if starts_at >= earliest and count < capacity:
                slots.append(
                    Slot(
                        starts_at=starts_at,
                        ends_at=ends_at,
                        provider_id=block.provider_id,
                    )
                )
            starts_at = starts_at + step

    appointments_per_provider: dict[uuid.UUID, int] = {}

    for appointment in appointments:
        current = appointments_per_provider.get(appointment.provider_id, 0)
        appointments_per_provider[appointment.provider_id] = current + 1

    best_by_start: dict[datetime, Slot] = {}

    for slot in slots:
        chosen = best_by_start.get(slot.starts_at)
        if chosen is None:
            best_by_start[slot.starts_at] = slot
            continue
        slot_rank = (
            appointments_per_provider.get(slot.provider_id, 0),
            slot.provider_id,
        )
        chosen_rank = (
            appointments_per_provider.get(chosen.provider_id, 0),
            chosen.provider_id,
        )
        if slot_rank < chosen_rank:
            best_by_start[slot.starts_at] = slot

    return [best_by_start[start] for start in sorted(best_by_start)]


def compute_available_days(
    *,
    first_day: date,
    last_day: date,
    timezone: str,
    now: datetime,
    duration: int,
    slot_interval: int,
    min_notice: int,
    capacity: int,
    blocks_by_weekday: dict[int, list[AvailabilityBlock]],
    appointments: list[BookedAppointment],
) -> list[date]:

    days: list[date] = []
    day = first_day

    while day <= last_day:
        day_start, day_end = day_bounds(day, timezone)

        day_appointments = [
            appointment
            for appointment in appointments
            if appointment.starts_at < day_end and appointment.ends_at > day_start
        ]
        slots = compute_slots(
            day=day,
            timezone=timezone,
            now=now,
            duration=duration,
            slot_interval=slot_interval,
            min_notice=min_notice,
            capacity=capacity,
            blocks=blocks_by_weekday.get(day.weekday(), []),
            appointments=day_appointments,
        )

        if slots:
            days.append(day)

        day += timedelta(days=1)

    return days
