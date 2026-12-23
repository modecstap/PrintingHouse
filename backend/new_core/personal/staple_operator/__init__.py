"""Staple operator staff catalog."""

from backend.new_core.personal.staple_operator.factory import StapleOperatorFactory
from backend.new_core.personal.staple_operator.staple_operator import StapleOperator, StapleOperatorID
from backend.new_core.personal.staple_operator.repository import (
    StapleOperatorIdOccupied,
    StapleOperatorNotFound,
    StapleOperatorInUse,
    StapleOperatorRepository,
)
from backend.new_core.personal.staple_operator.service import StapleOperatorCatalog


__all__ = [
    "StapleOperator",
    "StapleOperatorCatalog",
    "StapleOperatorFactory",
    "StapleOperatorID",
    "StapleOperatorIdOccupied",
    "StapleOperatorNotFound",
    "StapleOperatorInUse",
    "StapleOperatorRepository",
]
