# Design decisions

Why the framework is built the way it is, written in my own words.

## 1. One API client for all requests

**Decision:** All requests live in `clients/booking_client.py`. Tests never call `requests` directly; fixtures in `conftest.py` give them the client.

**Why:** I wanted to keep the logic of the requests in one separate file. If something in the API changes tomorrow, such as the URL or the way authentication works, only one file needs to be edited. The tests are also easier to read: they say *what* to check, and the client knows *how* to call the API.

**In short:** "Tests say what to check; the client knows how to call the API. An API change means editing one file, not every test."

## 2. Session scope for the clients, function scope for the token and bookings

**Decision:** `client` and `auth_client` are session-scoped. `auth_token`, `create_booking` and `booking` are function-scoped.

**Why:** The clients are general, heavy things to set up, and many tests reuse them, so they are created once per run. A booking is specific to one test: if one booking were shared and one test deleted it, another test would fail.

The token used to be session-scoped too. During one run, the public API reset itself: booking IDs restarted from low numbers, and every request with the old token got `403 Forbidden`. The request logs made this visible. A token is state the server can invalidate, and a shared environment can do that at any time, so each test now gets a fresh token. That costs one extra request per test, in exchange for runs that don't break on a reset.

**In short:** "Objects without server state are shared for speed; anything the server can change or invalidate, like tokens and test data, is created per test."

## 3. A factory fixture for every booking

**Decision:** Every booking is created through the `create_booking` factory fixture. The `booking` fixture is built on top of it.

**Why:** The `booking` fixture only cleaned up its own booking. When a test needed to create another booking, for example to check the create response with its own data, I had to clean it up myself in every test. The factory records every booking it creates and deletes them all after the test, even if the test fails, and even if the API wrongly accepts invalid data.

**How to choose:** Is creating the booking the thing I'm testing? Yes: use `create_booking`. No, I only need a booking to exist: use `booking`.

**In short:** "Every resource the tests create goes through a factory fixture, so cleanup is guaranteed and lives in one place."

## 4. Check what was stored, not only the status code

**Decision:** After a create, update or delete, tests check the saved data, either in the create response or with a follow-up `GET`.

**Why:** The status code is what the server claims. I also make sure the expected result is really there. Example: creating a booking with a price of `0.4` returned `200 OK`, but the saved price was `0`: the API silently truncated it (Bug 4). A status-only test would have passed.

**In short:** "The status code is what the server claims; I also check what was actually stored."

## 5. Separate tests for "no token" and "401"

**Decision:** For invalid credentials there are two tests: one checks that no token is returned (it must pass), and one checks for `401` (a strict `xfail`, because of Bug 1).

**Why:** Each test checks a separate thing. An `xfail` covers the whole test: if both checks were in one `xfail` test and the API started returning a token for wrong credentials, the test would still fail "as expected", and I would not see the change. The no-token check passes on the real API, so it actively guards security. The 401 check is a strict `xfail`, so pytest tells me when Bug 1 is fixed.

**In short:** "One test, one reason to fail."

## 6. One problem per validation case

**Decision:** Each validation case breaks exactly one field. Impossible dates are chosen so that, even if the API rolls them over into a real date, the date order stays correct.

**Why:** If a case broke two things at once, I could not isolate why it failed or why it passed. It's a controlled experiment: change one variable and keep everything else valid.

## 7. Relative dates for valid data, fixed 2099 dates for invalid cases

**Decision:** `valid_booking()` uses dates relative to today (`future_date(30)` and `future_date(35)`). The validation cases use fixed date strings in 2099.

**Why:** Relative dates keep valid data valid on any day the tests run, so it never goes stale. For the invalid cases, date arithmetic can't help: a `date` object is always a valid date, so impossible dates like December 45th and wrong formats like `2099/12/01` can only be written as strings. Exact values also keep the before/after relationship readable, and the year 2099 keeps them from going stale.

## 8. Smoke is a marker, not a separate set of tests

**Decision:** Four existing tests are tagged `@pytest.mark.smoke`: the API is up, login works, a booking can be created, and it reads back correctly. Run them with `pytest -m smoke`.

**Why:** Smoke tests check that the main flow works. I didn't want repeated tests, so I marked existing tests instead of copying them. Smoke covers happy paths only; the negative tests stay in the full suite, which CI runs on every push.

## 9. A base client with one client per endpoint group

**Decision:** `BaseClient` holds the shared request logic: the session, the base URL and the auth headers. `AuthClient` (`/auth`) and `BookingClient` (`/booking`) inherit from it and only list their endpoints. Every request goes through one method, `_request()`. Each client has its own session-scoped fixture: `client` and `auth_client`.

**Why:** The old single client repeated the auth header code in update and delete, and every method built the URL from the base URL itself. Now that logic is written once. Because every request goes through `_request()`, behavior that every request needs, like logging, can be added there once instead of in every method.

`AuthClient` needs its own fixture because `auth()` moved out of `BookingClient`: the `client` fixture no longer has it. Both the `auth_token` fixture and the tests in `test_auth.py` need an `AuthClient`, so the `auth_client` fixture creates it once and shares it.

**In short:** "Shared request logic lives in a base class, and each endpoint group has its own client and its own fixture. Every request goes through one method."
