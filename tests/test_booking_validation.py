import pytest

from data.bookings import valid_booking, future_date

ACCEPTS_INVALID = pytest.mark.xfail(
    reason="Bug 2: invalid data is accepted (200)", strict=True
)
SERVER_ERROR = pytest.mark.xfail(
    reason="Bug 3: returns 500 instead of 400", strict=True
)


positive_edge_values = pytest.mark.parametrize(
    "override",
    [
        pytest.param({"firstname": "Anna-Maria"}, id="hyphenated_firstname"),
        pytest.param({"lastname": "O'Conor"}, id="apostrophe_lastname"),
        pytest.param({"totalprice": 0}, id="zero_totalprice"),
        pytest.param({"depositpaid": False}, id="depositpaid_false"),
        pytest.param(
            {"bookingdates": {"checkin": future_date(10), "checkout": future_date(10)}},
            id="same_day_booking",
        ),
        pytest.param(
            {"bookingdates": {"checkin": future_date(10), "checkout": future_date(11)}},
            id="one_night_stay",
        ),
        pytest.param(
            {"totalprice": 0.6},
            id="fraction_totalprice",
            marks=pytest.mark.xfail(
                reason="Bug 4: decimal price is silently truncated (0.4 → 0, 0.6 → 0)",
                strict=True,
            ),
        ),
    ],
)

invalid_values = pytest.mark.parametrize(
    "override",
    [
        pytest.param({"firstname": ""}, id="empty_firstname", marks=ACCEPTS_INVALID),
        pytest.param({"lastname": ""}, id="empty_lastname", marks=ACCEPTS_INVALID),
        pytest.param(
            {"totalprice": -100}, id="negative_totalprice", marks=ACCEPTS_INVALID
        ),
        pytest.param(
            {"totalprice": "abc"}, id="text_as_totalprice", marks=ACCEPTS_INVALID
        ),
        pytest.param({"depositpaid": None}, id="null_depositpaid", marks=SERVER_ERROR),
    ],
)

missing_fields = pytest.mark.parametrize(
    "field",
    [
        pytest.param("firstname", id="no_firstname"),
        pytest.param("lastname", id="no_lastname"),
        pytest.param("totalprice", id="no_totalprice"),
        pytest.param("depositpaid", id="no_depositpaid"),
        pytest.param("bookingdates", id="no_bookingdates"),
    ],
)

invalid_dates = pytest.mark.parametrize(
    "override",
    [
        pytest.param(
            {"bookingdates": {"checkout": "2099-09-06"}},
            id="no_checkin",
            marks=SERVER_ERROR,
        ),
        pytest.param(
            {"bookingdates": {"checkin": "2099-09-06"}},
            id="no_checkout",
            marks=SERVER_ERROR,
        ),
        pytest.param(
            {"bookingdates": {"checkin": "", "checkout": "2099-10-12"}},
            id="empty_checkin",
            marks=ACCEPTS_INVALID,
        ),
        pytest.param(
            {"bookingdates": {"checkin": "2099-09-12", "checkout": ""}},
            id="empty_checkout",
            marks=ACCEPTS_INVALID,
        ),
        pytest.param(
            {"bookingdates": {"checkin": "2099-10-12", "checkout": "2099-09-12"}},
            id="checkout_before_checkin",
            marks=ACCEPTS_INVALID,
        ),
        pytest.param(
            {"bookingdates": {"checkin": "2077-36-12", "checkout": "2099-09-05"}},
            id="impossible_date_checkin",
            marks=ACCEPTS_INVALID,
        ),
        pytest.param(
            {"bookingdates": {"checkin": "2099-10-12", "checkout": "2099-12-45"}},
            id="impossible_date_checkout",
            marks=ACCEPTS_INVALID,
        ),
        pytest.param(
            {"bookingdates": {"checkin": "2099/09/12", "checkout": "2099-10-12"}},
            id="wrong_format_checkin",
            marks=ACCEPTS_INVALID,
        ),
        pytest.param(
            {"bookingdates": {"checkin": "2099-09-12", "checkout": "2099/10/12"}},
            id="wrong_format_checkout",
            marks=ACCEPTS_INVALID,
        ),
        pytest.param(
            {"bookingdates": {"checkin": "2099-9-12", "checkout": "2099-10-12"}},
            id="wrong_format_digits_count_checkin",
            marks=ACCEPTS_INVALID,
        ),
        pytest.param(
            {"bookingdates": {"checkin": "2099-09-12", "checkout": "23026-10-12"}},
            id="wrong_format_digits_count_checkout",
            marks=ACCEPTS_INVALID,
        ),
    ],
)


@positive_edge_values
def test_create_booking_with_positive_edge_values_is_accepted(create_booking, override):
    data = valid_booking(**override)
    response = create_booking(data)
    assert response.status_code == 200
    body = response.json()
    assert isinstance(body["bookingid"], int) and body["bookingid"] > 0
    assert (
        body.get("booking") == data
    ), f"Expected booking data {data}, got {body.get('booking')}"


@invalid_values
def test_create_booking_with_invalid_values_is_rejected(create_booking, override):
    invalid_data = valid_booking(**override)
    response = create_booking(invalid_data)
    assert response.status_code == 400
    assert "bookingid" not in response.text, "Invalid booking is created!"


@missing_fields
@SERVER_ERROR
def test_create_booking_with_missing_field_is_rejected(create_booking, field):
    data = valid_booking()
    del data[field]
    response = create_booking(data)
    assert response.status_code == 400
    assert "bookingid" not in response.text, "Invalid booking is created!"


@invalid_dates
def test_create_booking_with_invalid_dates_is_rejected(create_booking, override):
    invalid_data = valid_booking(**override)
    response = create_booking(invalid_data)
    assert response.status_code == 400
    assert "bookingid" not in response.text, "Invalid booking is created!"


def test_create_booking_with_unknown_field_does_not_store_it(create_booking):
    invalid_data = valid_booking(unknown_field="123")
    response = create_booking(invalid_data)
    assert response.status_code in (200, 400), response.text
    if response.ok:
        assert (
            "unknown_field" not in response.json()["booking"]
        ), "Unknown field is created!"


def test_create_booking_without_additionalneeds_is_accepted(create_booking):
    data = valid_booking()
    del data["additionalneeds"]
    response = create_booking(data)
    assert response.status_code == 200
    body = response.json()
    assert isinstance(body["bookingid"], int) and body["bookingid"] > 0
    assert (
        body.get("booking") == data
    ), f"Expected booking data {data}, got {body.get('booking')}"
