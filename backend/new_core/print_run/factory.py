"""Builds print run ids from the store."""

from backend.new_core.order.order import OrderID
from backend.new_core.print_run.print_run import PrintRunID
from backend.new_core.print_run.repository import PrintRunRepository


__all__ = ["PrintRunFactory"]

class PrintRunFactory:
    """Allocates print run ids."""

    def __init__(self, print_runs: PrintRunRepository) -> None:
        """Initializes this instance.

        :param print_runs: the print runs.
        """
        self._print_runs = print_runs

    def next_id(self, for_order: OrderID) -> PrintRunID:
        """Returns the next print run id for this order.

        :param for_order: the order the id is scoped to.

        :return: the PrintRunID result.
        """
        return self._print_runs.generate_id(for_order)
