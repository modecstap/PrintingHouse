"""staple operator catalog."""

from backend.storage.personal.staple_operator.repository import SqlStapleOperatorRepository
from backend.storage.personal.staple_operator.tables import StapleOperatorRow

__all__ = ["StapleOperatorRow", "SqlStapleOperatorRepository"]
