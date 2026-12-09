import requests
from clients.base_client import BaseClient


class AuthClient(BaseClient):
    """Client for the login endpoint (/auth)."""

    def auth(self, username: str, password: str) -> requests.Response:
        """Authenticates with the API and returns the response."""
        return self._request(
            "POST", "/auth", json={"username": username, "password": password}
        )
