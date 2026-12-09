import requests

from utils.log_request import log_request


class BaseClient:
    """Shared request logic for all API clients: session, base URL and auth headers."""

    def __init__(self, base_url: str):
        """Initializes all clients with the base URL of the API."""
        self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update(
            {"Content-Type": "application/json", "Accept": "application/json"}
        )

    @log_request
    def _request(self, method: str, path: str, **kwargs) -> requests.Response:
        """Sends an HTTP request to path, relative to the base URL. Every client method goes through here."""
        url = self.base_url + path
        return self.session.request(method, url, **kwargs)

    @staticmethod
    def _auth_headers(token: str | None) -> dict:
        """Returns the auth cookie for a token, or an empty dict without one."""
        return {"Cookie": f"token={token}"} if token else {}
