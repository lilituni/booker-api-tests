from collections.abc import Callable
import functools
import logging
import time

import requests

logger = logging.getLogger(__name__)


def log_request(
    func: Callable[..., requests.Response],
) -> Callable[..., requests.Response]:
    """Logs the HTTP method, URL, status code and duration of each request."""

    @functools.wraps(func)
    def wrapper(*args, **kwargs) -> requests.Response:
        start = time.perf_counter()
        try:
            response = func(*args, **kwargs)
        except Exception as exc:
            elapsed_ms = (time.perf_counter() - start) * 1000
            logger.warning(
                "%s failed after %.0f ms: %s", func.__name__, elapsed_ms, exc
            )
            raise
        else:
            elapsed_ms = (time.perf_counter() - start) * 1000
            logger.info(
                "%s %s -> %s (%.0f ms)",
                response.request.method,
                response.url,
                response.status_code,
                elapsed_ms,
            )
            return response

    return wrapper
