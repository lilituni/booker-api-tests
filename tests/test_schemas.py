from utils.assertions import assert_matches_schema
from models.auth import AuthTokenSchema
from models.booking import (
    BookingSchema,
    CreatedBookingSchema,
    BookingIdSchema,
)
from data.bookings import valid_booking

from config import BOOKER_USERNAME, BOOKER_PASSWORD


def test_get_booking_schema_matches_response(client, booking):
    response = client.get_booking(booking.id)
    assert_matches_schema(response, BookingSchema)


def test_get_bookings_list_schema_matches_response(client):
    response = client.get_bookings()
    assert_matches_schema(response, list[BookingIdSchema])


def test_create_booking_schema_matches_response(create_booking):
    data = valid_booking()
    response = create_booking(data)
    assert_matches_schema(response, CreatedBookingSchema)


def test_update_booking_with_token_schema_matches_response(client, booking, auth_token):
    booking_data = valid_booking(firstname="UpdatedName")
    response = client.update_booking(booking.id, booking_data, auth_token)
    assert_matches_schema(response, BookingSchema)


def test_auth_with_valid_credentials_schema_matches_response(auth_client):
    response = auth_client.auth(BOOKER_USERNAME, BOOKER_PASSWORD)
    assert_matches_schema(response, AuthTokenSchema)
