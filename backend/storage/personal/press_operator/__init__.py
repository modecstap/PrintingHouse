"""press operator catalog."""

from backend.storage.personal.press_operator.repository import SqlPressOperatorRepository
from backend.storage.personal.press_operator.tables import PressOperatorRow

__all__ = ["PressOperatorRow", "SqlPressOperatorRepository"]
