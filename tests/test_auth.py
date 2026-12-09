import pytest

from config import BOOKER_USERNAME, BOOKER_PASSWORD

invalid_credentials = pytest.mark.parametrize(
    "username, password",
    [
        pytest.param("", "", id="empty_credentials"),
        pytest.param(BOOKER_USERNAME, "", id="valid_username_empty_password"),
        pytest.param("", BOOKER_PASSWORD, id="empty_username_valid_password"),
        pytest.param(
            "invalid_user", BOOKER_PASSWORD, id="invalid_username_valid_password"
        ),
        pytest.param(
            BOOKER_USERNAME, "invalid_pass", id="valid_username_invalid_password"
        ),
        pytest.param(
            "invalid_user", "invalid_pass", id="invalid_username_invalid_password"
        ),
    ],
)


@invalid_credentials
@pytest.mark.xfail(
    reason="Bug 1: returns 200 with 'Bad credentials' instead of 401", strict=True
)
def test_auth_with_invalid_credentials_returns_401(auth_client, username, password):
    response = auth_client.auth(username, password)
    assert response.status_code == 401


@invalid_credentials
def test_auth_with_invalid_credentials_returns_no_token(
    auth_client, username, password
):
    response = auth_client.auth(username, password)
    token = response.json().get("token")
    assert not token, "A token was returned for invalid credentials!"


@pytest.mark.smoke
def test_auth_with_valid_credentials_returns_token(auth_client):
    response = auth_client.auth(BOOKER_USERNAME, BOOKER_PASSWORD)
    assert response.status_code == 200
    token = response.json().get("token")
    assert token, "Token is empty in the response"
    assert isinstance(token, str), "Token is not a string"
