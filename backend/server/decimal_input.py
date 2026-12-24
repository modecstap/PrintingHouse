"""Parse user decimal strings that may use a comma separator."""

from backend.new_core.values.money import decimal_from_amount_str

__all__ = ["decimal_from_amount_str"]