"""Response body for catalog create endpoints that return only the new id."""

from pydantic import BaseModel

__all__ = ["CreatedIdDto"]


class CreatedIdDto(BaseModel):
    """Created Id Dto.
    """
    id: int