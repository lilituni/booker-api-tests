from models.base import StrictSchema


class AuthTokenSchema(StrictSchema):
    """Token returned by the API after a successful login."""

    token: str
