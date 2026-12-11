# booker-api-tests

[![tests](https://github.com/lilituni/booker-api-tests/actions/workflows/tests.yml/badge.svg)](https://github.com/lilituni/booker-api-tests/actions/workflows/tests.yml)

An API test automation framework in **Python and pytest** for [Restful Booker](https://restful-booker.herokuapp.com), a public practice API for hotel bookings.

It shows how I set up a maintainable test framework from scratch: a reusable API client, fixtures with guaranteed cleanup, risk-based coverage, and CI on every push.

## What's covered

| Area | What is checked | Where |
|---|---|---|
| **Smoke** | The API is up, login works, a booking can be created, and it reads back correctly | marker `smoke` |
| **Create** | Returns a positive booking ID and the data that was sent | `tests/test_booking_crud.py` |
| **Read** | A created booking reads back unchanged; an unknown ID returns 404 | `tests/test_booking_crud.py` |
| **Update** | With a valid token, the response **and the saved data** change. Without a token or with an invalid one: 403, and the saved data stays unchanged | `tests/test_booking_crud.py` |
| **Delete** | With a valid token, the booking is gone (404). Without a token or with an invalid one: 403, and the booking still exists | `tests/test_booking_crud.py` |
| **Auth** | Valid login returns a token. Invalid credentials (6 cases: empty, wrong username, wrong password, combinations) return no token; the 401 check is a known bug (`xfail`) | `tests/test_auth.py` |
| **Validation** | Invalid values, missing fields and invalid dates must be rejected with 400 (currently known bugs, marked `xfail`). Valid edge values must be accepted and stored unchanged: a hyphenated name, an apostrophe, a zero price, `depositpaid: false`, a same-day and a one-night stay, and a booking without `additionalneeds`. An unknown field must not be stored | `tests/test_booking_validation.py` |
| **Headers** | Every endpoint that returns a JSON body (get list, get one, create, update, login, failed login) labels it `Content-Type: application/json`. Error responses are pinned as plain text (an observation) | `tests/test_headers.py` |
| **Schemas** | Every JSON response (get list, get one, create, update, login) matches a strict schema: all required fields present, exact types, no unknown fields. Nested objects, such as the booking dates, are validated too | `tests/test_schemas.py` |
| **Framework** | Unit tests for the retry decorator: retries until success, raises after the last attempt, doesn't retry unexpected errors. Unit tests for the logging decorator: a request is logged with its method, URL and status; a failed request is logged as a warning and the error is re-raised | `tests/test_retry.py`, `tests/test_log_request.py` |

## Design

```
clients/base_client.py      Shared request logic: session, URLs, auth headers
clients/auth_client.py      Login endpoint (/auth)
clients/booking_client.py   Booking endpoints (/booking)
data/bookings.py            Test data builder and the Booking class
models/                     Response schemas (pydantic): the shape of every JSON response
conftest.py                 Fixtures: setup and cleanup
tests/                      What to check
utils/assertions.py         Shared checks: Content-Type and response schemas
utils/log_request.py        Logging decorator: method, URL, status and time of every request
utils/retry.py              Retry decorator (unit-tested, not applied to API calls yet)
```

- **A base client and one client per endpoint group.** `BaseClient` holds the shared request logic, and every request goes through one method, `_request()`, so behavior like logging can be added in one place. `AuthClient` and `BookingClient` inherit from it and only list their endpoints. Tests never call `requests` directly, so an API change is fixed in one place.
- **Every request is logged.** `@log_request` wraps `_request()` and logs the HTTP method, URL, status code and time taken, using Python's `logging` module. pytest shows these logs for failing tests, so a CI failure can be investigated without rerunning it. Request bodies and headers are never logged, so passwords and tokens stay out of the logs.
- **Factory fixture for cleanup.** Every booking a test creates goes through `create_booking`, which records its ID and deletes it after the test, even if the test fails. `booking` gives tests a ready-made booking through the same factory.
- **Session-scoped clients, a fresh token per test.** The clients hold no server state, so they are created once per run, which keeps the suite fast. The token is created per test, because the shared API resets itself regularly and invalidates old tokens. Bookings are function-scoped, so tests never share data.
- **Unique test data.** `valid_booking(**overrides)` builds valid data with a unique name; tests override only the fields they care about. Check-in and check-out dates are relative to today, so the data never goes stale.
- **Stored state, not just responses.** After update and delete calls, tests read the booking back to check what was actually saved.
- **Strict response schemas.** `models/` describes the shape of every JSON response, based on the API documentation. The schemas are strict: a wrong type (`"150"` instead of `150`) or an unknown field fails the test. The raw JSON text is validated, so nothing is converted along the way.
- **Own data only.** The API is public and resets regularly, so tests create the data they need and never rely on existing records.
- **No secrets in the repo.** Credentials come from environment variables or a local `.env` file, which is git-ignored.

The reasoning behind each of these choices is in [DECISIONS.md](DECISIONS.md).

## How to run

```bash
python -m venv .venv
.venv\Scripts\activate            # Windows
# source .venv/bin/activate       # macOS / Linux

pip install -r requirements.txt
copy .env.example .env            # Windows (cp on macOS / Linux)
```

Set `BOOKER_PASSWORD` in `.env` to the demo password from the Restful Booker documentation. Then:

```bash
pytest -v            # full suite
pytest -m smoke      # smoke tests only
pytest --log-cli-level=INFO   # show every request live
```

**Expected result:** every test either passes or is reported as `xfailed`. The `xfailed` tests are the known bugs listed under [Bugs found](#bugs-found); they are strict, so if a bug is ever fixed, the test is reported as a failure (`XPASS`) as a reminder to remove the mark. Any other failure means the API's behavior has changed.

## CI

GitHub Actions runs the full suite on every push and pull request (`.github/workflows/tests.yml`). The password is stored as the repository secret `BOOKER_PASSWORD`, and a JUnit XML report is uploaded as a build artifact.

## Bugs found

| # | Request | Expected | Actual | Impact |
|---|---|---|---|---|
| 1 | `POST /auth` with a wrong password | 401 Unauthorized | 200 OK with `{"reason": "Bad credentials"}` | A client that checks only the status code treats a failed login as a success |
| 2 | `POST /booking` with invalid data | 400 Bad Request | 200 OK, and the booking is created | Invalid data is stored: empty names, negative or text prices, impossible or wrongly formatted dates, checkout before checkin |
| 3 | `POST /booking` with a missing field or a null value | 400 Bad Request | 500 Internal Server Error | The server crashes on bad input instead of telling the client what is wrong |
| 4 | `POST /booking` with a decimal price | The price is stored as sent (or 400, if decimals aren't allowed) | 200 OK, and the price is silently truncated: `0.4` → `0`, `0.6` → `0` | Data is changed without any error, so nobody notices |

**Bug 1**
- **Found:** a CI run without the password secret still got `200 OK` from `POST /auth`.
- **Test:** `tests/test_auth.py`: the no-token check must pass; the 401 check is marked `xfail` (strict) until the bug is fixed.

**Bug 2**
- **Found:** the parametrized validation tests. 13 invalid inputs are accepted with `200 OK`: empty first or last name, a negative price, a price as text, and empty, impossible or wrongly formatted dates, including checkout before checkin.
- **Test:** `tests/test_booking_validation.py`: each case expects 400 and is marked `xfail` (strict) until the bug is fixed.

**Bug 3**
- **Found:** the validation tests. A missing required field (first name, last name, price, deposit, booking dates, check-in or check-out) or a null `depositpaid` returns `500 Internal Server Error`.
- **Test:** `tests/test_booking_validation.py`: each case expects 400 and is marked `xfail` (strict).

**Bug 4**
- **Found:** a positive edge-value test that checks the **stored** booking, not only the status code. A price of `0.4` came back as `0`. A follow-up check with `0.6` also returned `0`, so the API truncates rather than rounds.
- **Test:** `tests/test_booking_validation.py`, case `fraction_totalprice`: marked `xfail` (strict).

### Observations

Not bugs, but different from common REST conventions. Each one is pinned by a test that asserts the current behavior, so a change is noticed:

| Request | Convention | Actual | Pinned by |
|---|---|---|---|
| `DELETE /booking/{id}` with a valid token | 200 OK or 204 No Content | 201 Created | `test_delete_booking_removes_booking` |
| `PUT` / `DELETE /booking/{id}` without a token | 401 Unauthorized | 403 Forbidden | `test_update_booking_without_token_is_denied`, `test_delete_booking_without_token_is_denied` |
| `POST /booking` | 201 Created | 200 OK | `test_create_booking_returns_id_and_sent_data` |
| Error responses (`404` for an unknown booking, `403` with an invalid token) | A JSON body, labeled `application/json` | Plain text, `text/plain` | `test_not_found_response_is_plain_text`, `test_forbidden_response_is_plain_text` |

### Open questions

Rules the API documentation doesn't specify. The table shows the current behavior; on a real project I would confirm these rules with the product owner.

| Question | Current behavior | Covered by |
|---|---|---|
| Is a total price of `0` allowed (a free booking)? | Accepted and stored | `zero_totalprice` (positive edge case) |
| Are decimal prices allowed? | Accepted, but the decimal part is lost (Bug 4) | `fraction_totalprice` |
| Is a zero-night stay allowed? | Accepted and stored | `same_day_booking` |
| Should unknown fields be ignored or rejected? | Ignored (200, not stored) | `test_create_booking_with_unknown_field_does_not_store_it` |
| Is `additionalneeds` optional? The docs list it as a string and don't say. | Accepted without it, and returned without the field | `test_create_booking_without_additionalneeds_is_accepted` |

## Out of scope

Restful Booker is a shared public practice API, so some important kinds of testing are not possible or not responsible here:

| Area | Why it's out of scope here | How I'd cover it on a real project |
|---|---|---|
| **Database checks** | There is no access to the API's database | Query the database after each write, e.g. `SELECT` the booking by ID and compare it with the request. Here, a follow-up `GET` checks the stored state instead. |
| **Rate limiting** | No limits are documented, and flooding a shared public API would affect other users | Send requests above the documented limit and expect `429 Too Many Requests` with a `Retry-After` header |
| **Load and performance** | It runs on shared free hosting, so results wouldn't be meaningful, and the load would affect other users | Load tests with a tool such as JMeter or k6 against a dedicated environment |
| **Concurrency** | There is no documented behavior for two simultaneous updates (no ETags or version numbers), so there is nothing to assert | Two parallel updates to one record; expect the agreed behavior, e.g. `409 Conflict` or `412 Precondition Failed` |
| **Pagination** | The API has no pagination: `GET /booking` returns all IDs in one list | Check page size, the last page, an empty page, invalid page parameters, and that no record is repeated or skipped between pages |

## Roadmap

- [x] Auth tests: valid login, wrong password, missing or invalid token on protected endpoints
- [x] Parametrized validation tests for invalid booking data
- [x] More valid edge cases: `depositpaid: false`, a one-night stay, no `additionalneeds`
- [x] Base API client class: shared session, URL building and auth headers, with `AuthClient` and `BookingClient` inheriting from it
- [x] Logging decorator on every request: HTTP method, URL, status code and time taken
- [x] `Content-Type` header checks
- [x] Response schema validation with pydantic
- [ ] Partial update with `PATCH`: only the fields sent are changed
- [ ] Idempotency: deleting the same booking twice
- [ ] Filtering with query parameters
- [ ] Invalid payload handling (malformed JSON, wrong content type)
- [ ] Response time checks
- [ ] Security: very long strings and injection-style input in text fields (e.g. `additionalneeds`)
- [ ] Stricter pytest settings (`--strict-markers`, `xfail_strict`) and linting with ruff in CI
