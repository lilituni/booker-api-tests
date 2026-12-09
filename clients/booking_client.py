import requests
from clients.base_client import BaseClient


class BookingClient(BaseClient):
    """Client for the booking endpoints (/booking)."""

    def get_bookings(self) -> requests.Response:
        """Retrieves all bookings from the API."""
        return self._request("GET", "/booking")

    def create_booking(self, booking_data: dict) -> requests.Response:
        """Creates a new booking in the API."""
        return self._request("POST", "/booking", json=booking_data)

    def get_booking(self, booking_id: int) -> requests.Response:
        """Retrieves a booking from the API."""
        return self._request("GET", f"/booking/{booking_id}")

    def update_booking(
        self, booking_id: int, booking_data: dict, token: str | None = None
    ) -> requests.Response:
        """Updates a booking in the API."""

        headers = self._auth_headers(token)
        return self._request(
            "PUT", f"/booking/{booking_id}", json=booking_data, headers=headers
        )

    def delete_booking(
        self, booking_id: int, token: str | None = None
    ) -> requests.Response:
        """Deletes a booking from the API."""
        headers = self._auth_headers(token)
        return self._request("DELETE", f"/booking/{booking_id}", headers=headers)
