"""Staff operator HTTP DTOs."""

from pydantic import BaseModel, ConfigDict

__all__ = ["OperatorDto", "OperatorWriteDto"]


class OperatorDto(BaseModel):
    """Operator Dto.
    """
    model_config = ConfigDict(extra="ignore")

    id: int
    name: str
    salary_by_operation: str


class OperatorWriteDto(BaseModel):
    """Operator Write Dto.
    """
    model_config = ConfigDict(extra="ignore")

    name: str
    salary_by_operation: str