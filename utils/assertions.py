from typing import Any

from pydantic import TypeAdapter, ValidationError
import pytest
import requests


def assert_content_type(response: requests.Response, expected: str) -> None:
    """Assert that the response body is labeled with the expected media type."""
    raw = response.headers.get("Content-Type", "")
    assert (
        raw.split(";")[0].strip().lower() == expected.lower()
    ), f"Expected {expected!r}, got Content-Type: {raw!r}"


def assert_matches_schema(response: requests.Response, schema: Any) -> Any:
    """Validate the response body against a schema, and return the parsed result."""
    try:
        return TypeAdapter(schema).validate_json(response.text)
    except ValidationError as error:
        pytest.fail(
            f"Response body does not match {schema}: {response.text}"
            f"\nValidation errors:\n{error}"
        )
