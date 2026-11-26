from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from uuid import uuid4

from ..data import booking_repository as repository, user_repository
from ..data.db import write_transaction
from .accounts import valid_email


def list_schedules(db, vehicle_type="", search="", limit=-1):
    schedules = []
    for row in repository.list_schedules(db, vehicle_type, search, limit):
        schedule = dict(row)
        schedule["fare_per_seat"] = None
        if row["base_fare"] is not None:
            schedule["fare_per_seat"] = calculate_fare(
                row["base_fare"], row["per_km"], row["distance_km"], 1
            )
        schedules.append(schedule)
    return schedules


def list_tickets(db, user_id, limit=-1):
    return repository.list_tickets(db, user_id, limit)


def calculate_fare(base, per_km, distance, seats):
    if type(seats) is not int or seats < 1:
        raise ValueError("Enter a valid number of seats.")
    try:
        amounts = [Decimal(str(value)) for value in (base, per_km, distance)]
        if any(not amount.is_finite() or amount < 0 for amount in amounts):
            raise ValueError("Fare amounts and distance must be finite, nonnegative numbers.")
        base, per_km, distance = amounts
        return ((base + per_km * distance) * seats).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )
    except InvalidOperation as error:
        raise ValueError("The fare values are invalid or too large.") from error


def ticket_price(db, schedule_id, seats, held_seats=0):
    if type(schedule_id) is not int or not 0 < schedule_id <= 9_223_372_036_854_775_807:
        raise ValueError("Select a valid schedule.")
    if type(seats) is not int or seats < 1:
        raise ValueError("Enter a valid number of seats.")
    schedule = repository.find_available_schedule(db, schedule_id)
    if schedule is None:
        raise ValueError("This schedule is unavailable.")
    if seats > schedule["remaining_seats"] + held_seats:
        raise ValueError("There are not enough seats available.")
    rule = repository.find_fare(db, schedule["vehicle_type"])
    if rule is None:
        raise ValueError("A fare has not been configured for this schedule.")
    return str(calculate_fare(rule["amount"], rule["per_km"], schedule["distance_km"], seats))


def book_ticket(db, schedule_id, seats, user_id, guest, make_code=None):
    if user_id is None:
        guest = tuple(value.strip() for value in guest)
        if not guest[0] or not guest[1]:
            raise ValueError("Guest name and phone are required.")
        if guest[2] and not valid_email(guest[2]):
            raise ValueError("Enter a valid guest email.")
        if len(guest[0]) > 120 or len(guest[1]) > 30 or len(guest[2]) > 180:
            raise ValueError("Use at most 120 characters for name, 30 for phone, and 180 for email.")
    with write_transaction(db):
        price = ticket_price(db, schedule_id, seats)
        if user_id is None:
            user_id = user_repository.add_guest(db, guest[0], guest[1], guest[2] or None)
        code = make_code() if make_code else "TCK-" + uuid4().hex[:12].upper()
        repository.add_ticket(db, user_id, schedule_id, price, seats, code)
    return user_id, code


def change_ticket(db, user_id, ticket_id, action, seats):
    if type(ticket_id) is not int or not 0 < ticket_id <= 9_223_372_036_854_775_807:
        raise ValueError("Select a valid ticket.")
    with write_transaction(db):
        ticket = repository.find_owned_ticket(db, ticket_id, user_id)
        if ticket is None:
            raise ValueError("Ticket not found.")
        if not ticket["upcoming"]:
            raise ValueError("The departure has already passed.")
        if action == "delete_ticket":
            repository.delete_ticket(db, ticket_id)
        elif action == "update_ticket":
            price = ticket_price(db, ticket["schedule_id"], seats, ticket["seats"])
            repository.update_ticket(db, ticket_id, price, seats)
        else:
            raise ValueError("Unknown ticket action.")
