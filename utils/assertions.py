import requests


def assert_content_type(response: requests.Response, expected: str) -> None:
    """Assert that the response body is labeled with the expected media type."""
    raw = response.headers.get("Content-Type", "")
    assert (
        raw.split(";")[0].strip().lower() == expected.lower()
    ), f"Expected {expected!r}, got Content-Type: {raw!r}"
