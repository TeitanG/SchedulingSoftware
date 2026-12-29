import uuid
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from App.service.slots import (
    AvailabilityBlock,
    BookedAppointment,
    compute_available_days,
    compute_slots,
    day_bounds,
)

TZ = ZoneInfo("America/Bogota")
DAY = date(2026, 12, 5)
YESTERDAY = datetime(2026, 12, 4, 12, 0, tzinfo=TZ)

ANA = uuid.UUID(int=1)
BETO = uuid.UUID(int=2)


def at(hour: int, minute: int = 0) -> datetime:
    """Instante aware del día de prueba, en hora de Bogotá."""
    return datetime(2026, 12, 5, hour, minute, tzinfo=TZ)


def block(
    provider_id: uuid.UUID, start: time = time(9, 0), end: time = time(10, 0)
) -> AvailabilityBlock:
    return AvailabilityBlock(provider_id=provider_id, start_time=start, end_time=end)


def appointment(
    provider_id: uuid.UUID, starts_at: datetime, ends_at: datetime
) -> BookedAppointment:
    return BookedAppointment(
        provider_id=provider_id, starts_at=starts_at, ends_at=ends_at
    )


def run(
    *,
    blocks: list[AvailabilityBlock],
    appointments: list[BookedAppointment] | None = None,
    now: datetime = YESTERDAY,
    duration: int = 30,
    slot_interval: int = 15,
    min_notice: int = 0,
    capacity: int = 1,
):
    return compute_slots(
        day=DAY,
        timezone="America/Bogota",
        now=now,
        duration=duration,
        slot_interval=slot_interval,
        min_notice=min_notice,
        capacity=capacity,
        blocks=blocks,
        appointments=appointments or [],
    )


def starts_of(slots) -> list[time]:
    return [slot.starts_at.time() for slot in slots]


# --- Capa 1: generar huecos dentro del bloque ---


def test_block_generates_slots_that_fit():
    slots = run(blocks=[block(ANA)])

    assert starts_of(slots) == [time(9, 0), time(9, 15), time(9, 30)]


def test_slot_ends_after_duration_not_interval():
    slots = run(blocks=[block(ANA)])

    assert slots[0].ends_at == at(9, 30)


def test_interval_different_from_duration():
    slots = run(blocks=[block(ANA)], duration=50, slot_interval=7)

    # 9:14 + 50 = 10:04, ya no cabe en el bloque
    assert starts_of(slots) == [time(9, 0), time(9, 7)]


def test_block_shorter_than_duration_gives_nothing():
    slots = run(blocks=[block(ANA, time(9, 0), time(9, 20))])

    assert slots == []


def test_no_blocks_returns_empty():
    assert run(blocks=[]) == []


def test_slots_have_business_offset():
    slots = run(blocks=[block(ANA)])

    assert slots[0].starts_at.utcoffset() == timedelta(hours=-5)


# --- Capa 2: anticipación mínima ---


def test_min_notice_skips_early_slots():
    slots = run(blocks=[block(ANA)], now=at(9, 10), min_notice=10)

    assert starts_of(slots) == [time(9, 30)]


def test_min_notice_exact_boundary_is_allowed():
    # earliest = 9:15 justo: el hueco de las 9:15 vale (>=, no >)
    slots = run(blocks=[block(ANA)], now=at(9, 10), min_notice=5)

    assert starts_of(slots) == [time(9, 15), time(9, 30)]


def test_now_in_utc_is_compared_as_instant():
    # 14:10 UTC = 9:10 en Bogotá
    now_utc = datetime(2026, 12, 5, 14, 10, tzinfo=ZoneInfo("UTC"))

    slots = run(blocks=[block(ANA)], now=now_utc, min_notice=10)

    assert starts_of(slots) == [time(9, 30)]


# --- Capa 3: capacidad ---


def test_capacity_one_blocks_overlapping_slots():
    slots = run(
        blocks=[block(ANA)],
        appointments=[appointment(ANA, at(9, 15), at(9, 45))],
    )

    assert slots == []


def test_capacity_two_allows_one_existing_appointment():
    slots = run(
        blocks=[block(ANA)],
        appointments=[appointment(ANA, at(9, 15), at(9, 45))],
        capacity=2,
    )

    assert starts_of(slots) == [time(9, 0), time(9, 15), time(9, 30)]


def test_appointment_touching_edges_does_not_block():
    slots = run(
        blocks=[block(ANA)],
        appointments=[
            appointment(ANA, at(8, 30), at(9, 0)),
            appointment(ANA, at(10, 0), at(10, 30)),
        ],
    )

    assert starts_of(slots) == [time(9, 0), time(9, 15), time(9, 30)]


def test_other_provider_appointment_does_not_block():
    slots = run(
        blocks=[block(BETO)],
        appointments=[appointment(ANA, at(9, 0), at(10, 0))],
    )

    assert starts_of(slots) == [time(9, 0), time(9, 15), time(9, 30)]
    assert all(slot.provider_id == BETO for slot in slots)


# --- Capa 4: un hueco por hora y desempate ---


def test_one_slot_per_start_time():
    slots = run(blocks=[block(ANA), block(BETO)])

    assert starts_of(slots) == [time(9, 0), time(9, 15), time(9, 30)]


def test_tie_break_prefers_fewer_appointments():
    # Ana tiene 2 citas por la tarde (no chocan con la mañana); Beto ninguna
    slots = run(
        blocks=[block(ANA), block(BETO)],
        appointments=[
            appointment(ANA, at(15, 0), at(15, 30)),
            appointment(ANA, at(16, 0), at(16, 30)),
        ],
    )

    assert all(slot.provider_id == BETO for slot in slots)


def test_tie_break_on_equal_load_prefers_lowest_id():
    # Orden de los bloques al revés, para que no gane "el primero que llegó"
    slots = run(blocks=[block(BETO), block(ANA)])

    assert all(slot.provider_id == ANA for slot in slots)


def test_busy_provider_replaced_by_free_one():
    slots = run(
        blocks=[block(ANA), block(BETO)],
        appointments=[appointment(ANA, at(9, 30), at(10, 0))],
    )

    by_start = {slot.starts_at.time(): slot.provider_id for slot in slots}
    assert by_start == {time(9, 0): BETO, time(9, 15): BETO, time(9, 30): BETO}


def test_result_sorted_even_if_blocks_are_not():
    slots = run(
        blocks=[
            block(ANA, time(14, 0), time(14, 30)),
            block(ANA, time(9, 0), time(9, 30)),
        ],
    )

    assert starts_of(slots) == [time(9, 0), time(14, 0)]


# --- day_bounds ---


def test_day_bounds_bogota():
    start, end = day_bounds(DAY, "America/Bogota")

    assert start == datetime(2026, 12, 5, 0, 0, tzinfo=TZ)
    assert end == datetime(2026, 12, 6, 0, 0, tzinfo=TZ)


def test_day_bounds_on_dst_change_has_23_hours():
    start, end = day_bounds(date(2026, 3, 8), "America/New_York")

    # Restar dos datetimes con la misma zona compara la hora de reloj (daría 24 h):
    # se pasan a UTC para medir el tiempo real transcurrido.
    utc = ZoneInfo("UTC")
    assert end.astimezone(utc) - start.astimezone(utc) == timedelta(hours=23)


# --- compute_available_days ---

NEXT_WEEK = DAY + timedelta(days=7)


def run_days(
    *,
    appointments: list[BookedAppointment] | None = None,
    now: datetime = YESTERDAY,
) -> list[date]:
    """Rango de sábado a sábado; Ana solo trabaja los sábados, de 9 a 10."""
    return compute_available_days(
        first_day=DAY,
        last_day=NEXT_WEEK,
        timezone="America/Bogota",
        now=now,
        duration=30,
        slot_interval=15,
        min_notice=0,
        capacity=1,
        blocks_by_weekday={DAY.weekday(): [block(ANA)]},
        appointments=appointments or [],
    )


def test_only_days_with_blocks_are_available():
    # También comprueba que el último día del rango cuenta.
    assert run_days() == [DAY, NEXT_WEEK]


def test_fully_booked_day_is_excluded():
    days = run_days(appointments=[appointment(ANA, at(9), at(10))])

    assert days == [NEXT_WEEK]


def test_partially_booked_day_is_available():
    days = run_days(appointments=[appointment(ANA, at(9), at(9, 30))])

    assert days == [DAY, NEXT_WEEK]


def test_day_is_excluded_when_its_slots_have_passed():
    assert run_days(now=at(11)) == [NEXT_WEEK]
