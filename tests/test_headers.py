from utils.assertions import assert_content_type
from data.bookings import valid_booking

from config import BOOKER_USERNAME, BOOKER_PASSWORD

JSON = "application/json"
PLAIN_TEXT = "text/plain"


def test_get_booking_returns_json_content_type(client, booking):
    response = client.get_booking(booking.id)
    assert_content_type(response, JSON)


def test_get_bookings_list_returns_json_content_type(client):
    response = client.get_bookings()
    assert_content_type(response, JSON)


def test_create_booking_returns_json_content_type(create_booking):
    data = valid_booking()
    response = create_booking(data)
    assert_content_type(response, JSON)


def test_update_booking_with_token_returns_json_content_type(
    client, booking, auth_token
):
    booking_data = valid_booking(firstname="UpdatedName")
    response = client.update_booking(booking.id, booking_data, auth_token)
    assert_content_type(response, JSON)


def test_auth_with_valid_credentials_returns_json_content_type(auth_client):
    response = auth_client.auth(BOOKER_USERNAME, BOOKER_PASSWORD)
    assert_content_type(response, JSON)


def test_auth_with_invalid_credentials_returns_json_content_type(auth_client):
    response = auth_client.auth("invalid_user", "invalid_pass")
    assert_content_type(response, JSON)


def test_not_found_response_is_plain_text(client):
    """Observation: error responses are plain text, not JSON. Pins the current behavior."""
    # precondition: check the header of a 404 only
    response = client.get_booking(999999999)
    assert response.status_code == 404, response.text
    assert_content_type(response, PLAIN_TEXT)


def test_forbidden_response_is_plain_text(client, booking):
    """Observation: error responses are plain text, not JSON. Pins the current behavior."""
    response = client.delete_booking(booking.id, token="invalid_token")
    # precondition: check the header of a 403 only
    assert response.status_code == 403, response.text
    assert_content_type(response, PLAIN_TEXT)
