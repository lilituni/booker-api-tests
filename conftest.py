from collections.abc import Callable, Iterator

import pytest

pytest.register_assert_rewrite("utils.assertions")

import requests

from config import BOOKER_BASE_URL, BOOKER_USERNAME, BOOKER_PASSWORD
from clients.booking_client import BookingClient
from clients.auth_client import AuthClient
from data.bookings import Booking, valid_booking

BookingFactory = Callable[[dict], requests.Response]


@pytest.fixture(scope="session")
def client() -> BookingClient:
    """A BookingClient shared by the whole test session."""
    return BookingClient(BOOKER_BASE_URL)


@pytest.fixture(scope="session")
def auth_client() -> AuthClient:
    """An AuthClient shared by the whole test session."""
    return AuthClient(BOOKER_BASE_URL)


@pytest.fixture(scope="session")
def auth_token(auth_client: AuthClient) -> str:
    """Logs in once and returns a valid token for the whole session."""
    response = auth_client.auth(BOOKER_USERNAME, BOOKER_PASSWORD)
    assert response.status_code == 200
    token = response.json().get("token")
    assert token, f"Auth failed: {response.text}"
    return token


@pytest.fixture
def create_booking(client: BookingClient, auth_token: str) -> Iterator[BookingFactory]:
    """Creates bookings for a test and deletes them afterwards.

    Yields a function that creates a booking from the given data.
    """
    created_ids: list[int] = []

    def _create(data: dict) -> requests.Response:
        response = client.create_booking(data)
        if response.ok:
            booking_id = response.json().get("bookingid")
            if booking_id:
                created_ids.append(booking_id)
        return response

    yield _create
    for booking_id in created_ids:
        client.delete_booking(booking_id, auth_token)


@pytest.fixture
def booking(create_booking: BookingFactory) -> Booking:
    """Creates a booking and returns its ID and data."""
    data = valid_booking()
    response = create_booking(data)
    assert response.status_code == 200
    booking_id = response.json().get("bookingid")
    assert booking_id, f"Booking creation failed: {response.text}"
    return Booking(id=booking_id, data=data)
