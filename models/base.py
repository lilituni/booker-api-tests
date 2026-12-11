from pydantic import BaseModel, ConfigDict


class StrictSchema(BaseModel):
    """Base for all response schemas: no type conversion, no unknown fields."""

    model_config = ConfigDict(strict=True, extra="forbid")
