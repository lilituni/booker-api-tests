from datetime import date

from models.base import StrictSchema


class BookingDatesSchema(StrictSchema):
    """Check-in and check-out dates of a booking."""

    checkin: date
    checkout: date


class BookingSchema(StrictSchema):
    """A booking as returned by the API."""

    firstname: str
    lastname: str
    totalprice: int
    depositpaid: bool
    bookingdates: BookingDatesSchema
    additionalneeds: str


class CreatedBookingSchema(StrictSchema):
    """A created booking with its ID."""

    bookingid: int
    booking: BookingSchema


class BookingIdSchema(StrictSchema):
    """One item of the booking list: only the ID."""

    bookingid: int
