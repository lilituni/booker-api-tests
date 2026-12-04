import uuid
from datetime import date, timedelta
from dataclasses import dataclass


@dataclass
class Booking:
    id: int
    data: dict


def future_date(days: int) -> str:
    """A date `days` from today, as YYYY-MM-DD."""
    return (date.today() + timedelta(days=days)).isoformat()


def valid_booking(**overrides: object) -> dict:
    """Returns valid booking data. Override any field for a specific test."""
    data = {
        "firstname": f"Test-{uuid.uuid4().hex[:8]}",  # unique every time
        "lastname": "Tester",
        "totalprice": 150,
        "depositpaid": True,
        "bookingdates": {"checkin": future_date(30), "checkout": future_date(35)},
        "additionalneeds": "Breakfast",
    }
    data.update(overrides)
    return data
