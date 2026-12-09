from types import SimpleNamespace
import logging

import pytest

from utils.log_request import log_request

METHOD = "GET"
FAKE_URL = "https://x/booking/1"
STATUS_CODE = 200


@log_request
def fake_request():
    fake = SimpleNamespace(
        request=SimpleNamespace(method=METHOD),
        url=FAKE_URL,
        status_code=STATUS_CODE,
    )
    return fake


@log_request
def failing_request():
    raise ConnectionError("network down")


def test_fake_response_log_contains_method_url_status(caplog):
    caplog.set_level(logging.INFO)
    fake_request()
    expected = f"{METHOD} {FAKE_URL} -> {STATUS_CODE}"
    assert expected in caplog.text, f"{expected!r} not in log: {caplog.text}"


def test_failed_request_is_logged_as_warning_and_reraised(caplog):
    with pytest.raises(ConnectionError):
        failing_request()
    assert any(
        r.levelname == "WARNING" for r in caplog.records
    ), "Failure is not logged as a warning"
