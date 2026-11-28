"""In-memory repository stubs for new_core behavior tests."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import TypeVar

from backend.new_core.equipment.cutter import Cutter, CutterID
from backend.new_core.equipment.cutter_repository import (
    CutterIdOccupied,
    CutterNotFound,
)
from backend.new_core.equipment.laminator import Laminator, LaminatorID
from backend.new_core.equipment.laminator_repository import (
    LaminatorIdOccupied,
    LaminatorNotFound,
)
from backend.new_core.equipment.printer import Printer, PrinterID
from backend.new_core.equipment.printer_repository import (
    PrinterIdOccupied,
    PrinterNotFound,
)
from backend.new_core.chroma import Chroma
from backend.new_core.chroma_repository import (
    ChromaAlreadyExists,
    ChromaNotFound,
)
from backend.new_core.edges import Edges
from backend.new_core.edges_repository import (
    EdgesNotFound,
    EdgesTripleExists,
)
from backend.new_core.format import Format
from backend.new_core.format_repository import FormatNotFound, FormatTripleExists
from backend.new_core.materials.film import Film, FilmID
from backend.new_core.materials.film_repository import FilmIdOccupied, FilmNotFound
from backend.new_core.materials.film_density import FilmDensity
from backend.new_core.materials.spring import (
    BobbinSpring,
    Spring,
    SpringID,
    SpringKind,
    StripSpring,
)
from backend.new_core.materials.spring_repository import (
    SpringIdOccupied,
    SpringNotFound,
)
from backend.new_core.errors import InvalidInput
from backend.new_core.materials.paper import Paper
from backend.new_core.materials.sheet import Sheet, SheetID
from backend.new_core.materials.sheet_repository import (
    SheetIdOccupied,
    SheetNotFound,
)
from backend.new_core.values.money import Money
from backend.new_core.order.order import Order, OrderID
from backend.new_core.order.repository import OrderIdOccupied, OrderNotFound
from backend.new_core.personal.cutter_operator import (
    CutterOperator,
    CutterOperatorID,
)
from backend.new_core.personal.cutter_operator_repository import (
    CutterOperatorIdOccupied,
    CutterOperatorNotFound,
)
from backend.new_core.personal.die_cutter_operator import (
    DieCutterOperator,
    DieCutterOperatorID,
)
from backend.new_core.personal.die_cutter_operator_repository import (
    DieCutterOperatorIdOccupied,
    DieCutterOperatorNotFound,
)
from backend.new_core.personal.laminator_operator import (
    LaminatorOperator,
    LaminatorOperatorID,
)
from backend.new_core.personal.laminator_operator_repository import (
    LaminatorOperatorIdOccupied,
    LaminatorOperatorNotFound,
)
from backend.new_core.personal.press_operator import (
    PressOperator,
    PressOperatorID,
)
from backend.new_core.personal.press_operator_repository import (
    PressOperatorIdOccupied,
    PressOperatorNotFound,
)
from backend.new_core.reference.reference import Reference
from backend.new_core.reference.repository import (
    ReferenceAlreadyExists,
    ReferenceNotFound,
)

__all__ = [
    "T",
    "InMemoryOrderRepository",
    "InMemoryUnitOfWork",
    "InMemoryFormatRepository",
    "InMemoryEdgesRepository",
    "InMemoryChromaRepository",
    "InMemoryFilmRepository",
    "InMemorySpringRepository",
    "InMemorySheetRepository",
    "InMemoryPrinterRepository",
    "InMemoryPressOperatorRepository",
    "InMemoryLaminatorRepository",
    "InMemoryLaminatorOperatorRepository",
    "InMemoryCutterRepository",
    "InMemoryCutterOperatorRepository",
    "InMemoryDieCutterOperatorRepository",
    "InMemoryReferenceRepository",
]

T = TypeVar("T")


@dataclass
class InMemoryFormatRepository:
    """In-memory format value catalog."""

    _items: list[Format] = field(default_factory=list)

    def __init__(self, items: tuple[Format, ...] = ()) -> None:
        self._items = list(items)

    def all(self) -> tuple[Format, ...]:
        return tuple(self._items)

    def new(self, value: Format) -> None:
        if value in self._items:
            raise FormatTripleExists(value)
        self._items.append(value)

    def delete(self, value: Format) -> None:
        for index, item in enumerate(self._items):
            if item == value:
                del self._items[index]
                return
        raise FormatNotFound("delete", value)


@dataclass
class InMemoryEdgesRepository:
    """In-memory edges value catalog."""

    _items: list[Edges] = field(default_factory=list)

    def __init__(self, items: tuple[Edges, ...] = ()) -> None:
        self._items = list(items)

    def all(self) -> tuple[Edges, ...]:
        return tuple(self._items)

    def new(self, value: Edges) -> None:
        if value in self._items:
            raise EdgesTripleExists(value)
        self._items.append(value)

    def delete(self, value: Edges) -> None:
        for index, item in enumerate(self._items):
            if item == value:
                del self._items[index]
                return
        raise EdgesNotFound("delete", value)


@dataclass
class InMemoryChromaRepository:
    """In-memory chroma value catalog."""

    _items: list[Chroma] = field(default_factory=list)

    def __init__(self, items: tuple[Chroma, ...] = ()) -> None:
        self._items = list(items)

    def all(self) -> tuple[Chroma, ...]:
        return tuple(self._items)

    def new(self, value: Chroma) -> None:
        if value in self._items:
            raise ChromaAlreadyExists(value)
        self._items.append(value)

    def delete(self, value: Chroma) -> None:
        for index, item in enumerate(self._items):
            if item == value:
                del self._items[index]
                return
        raise ChromaNotFound("delete", value)


@dataclass
class InMemoryOrderRepository:
    """Stores orders in a dict."""

    orders: dict[OrderID, Order] = field(default_factory=dict)
    _next_id: int = 0

    def take(self, order_id: OrderID) -> Order:
        """Handles take.

        :param order_id: id of the order.

        :raises OrderNotFound: when the operation fails.

        :return: the Order result.
        """
        try:
            return self.orders[order_id]
        except KeyError as exc:
            raise OrderNotFound("take", order_id) from exc

    def next_id(self) -> OrderID:
        """Handles generate id.

        :return: the OrderID result.
        """
        order_id = OrderID(self._next_id)
        self._next_id += 1
        return order_id

    def save(self, order: Order) -> None:
        """Persists the save.

        :param order: the order.

        :raises OrderIdOccupied: when the operation fails.
        """
        if order.id in self.orders:
            raise OrderIdOccupied("save", order.id)
        self.orders[order.id] = order

    def replace(self, order: Order) -> None:
        """Replaces the replace.

        :param order: the order.

        :raises OrderNotFound: when the operation fails.
        """
        if order.id not in self.orders:
            raise OrderNotFound("replace", order.id)
        self.orders[order.id] = order

    def take_latest(self, limit: int) -> tuple[Order, ...]:
        """Handles take latest.

        :param limit: the limit.

        :return: the tuple[Order, ...] result.
        """
        if limit <= 0:
            return ()
        ids = sorted(
            self.orders,
            key=lambda order_id: order_id.value,
            reverse=True)
        return tuple(self.orders[order_id] for order_id in ids[:limit])

    def delete(self, order_id: OrderID) -> None:
        """Removes the order with this id.

        :param order_id:

        :raises OrderNotFound: when the operation fails.
        """
        if order_id not in self.orders:
            raise OrderNotFound("delete", order_id)
        del self.orders[order_id]


@dataclass
class InMemoryUnitOfWork:
    """Snapshot rollback for in-memory order store."""

    orders: InMemoryOrderRepository = field(
        default_factory=InMemoryOrderRepository)

    def transaction(self, work: Callable[[], T]) -> T:
        """Handles transaction.

        :param work: the work.

        :return: the T result.
        """
        orders_snapshot = dict(self.orders.orders)
        try:
            return work()
        except Exception:
            self.orders.orders.clear()
            self.orders.orders.update(orders_snapshot)
            raise


@dataclass
class InMemoryFilmRepository:
    """In Memory Film Repository.
    """
    items: dict[FilmID, Film] = field(default_factory=dict)
    _next_id: int = 0

    def take(self, film_id: FilmID) -> Film:
        """Handles take.

        :param film_id: id of the film.

        :raises FilmNotFound: when the operation fails.

        :return: the Film result.
        """
        try:
            return self.items[film_id]
        except KeyError as exc:
            raise FilmNotFound("take", film_id) from exc

    def take_all(self) -> tuple[Film, ...]:
        """Handles take all.

        :return: the tuple[Film, ...] result.
        """
        return tuple(
            self.items[film_id]
            for film_id in sorted(self.items, key=lambda item: item.value)
        )

    def next_id(self) -> FilmID:
        """Returns the next film id, skipping occupied keys.

        :return: the FilmID result.
        """
        while True:
            film_id = FilmID(self._next_id)
            self._next_id += 1
            if film_id not in self.items:
                return film_id

    def save(self, film: Film) -> None:
        """Stores the film under its id.

        :param film: the film.

        :raises FilmIdOccupied: when the operation fails.
        """
        if film.id in self.items:
            raise FilmIdOccupied("save", film.id)
        self.items[film.id] = film

    def replace(self, film: Film) -> None:
        """Replaces the replace.

        :param film: the film.

        :raises FilmNotFound: when the operation fails.
        """
        if film.id not in self.items:
            raise FilmNotFound("replace", film.id)
        self.items[film.id] = film

    def delete(self, film_id: FilmID) -> None:
        """Deletes the delete.

        :param film_id: id of the film.

        :raises FilmNotFound: when the operation fails.
        """
        if film_id not in self.items:
            raise FilmNotFound("delete", film_id)
        del self.items[film_id]

    def distinct_film_densities(self) -> tuple[int, ...]:
        """Handles distinct film densities.

        :return: the tuple[int, ...] result.
        """
        values = {film.density.value for film in self.items.values()}
        return tuple(sorted(values))


@dataclass
class InMemorySpringRepository:
    """In-memory spring catalog for behavior tests."""

    items: dict[SpringID, Spring] = field(default_factory=dict)
    _next_id: int = 0

    def take(self, spring_id: SpringID) -> Spring:
        """Returns the spring with this id.

        :param spring_id: id of the spring.

        :raises SpringNotFound: when the row is missing.

        :return: the Spring result.
        """
        try:
            return self.items[spring_id]
        except KeyError as exc:
            raise SpringNotFound("take", spring_id) from exc

    def take_all(self) -> tuple[Spring, ...]:
        """Returns every stored spring.

        :return: the tuple[Spring, ...] result.
        """
        return tuple(
            self.items[spring_id]
            for spring_id in sorted(self.items, key=lambda item: item.value)
        )

    def next_id(self) -> SpringID:
        """Returns the next spring id, skipping occupied keys.

        :return: the SpringID result.
        """
        while True:
            spring_id = SpringID(self._next_id)
            self._next_id += 1
            if spring_id not in self.items:
                return spring_id

    def save(self, spring: BobbinSpring | StripSpring) -> None:
        """Stores the spring under its id.

        :param spring: the spring.

        :raises SpringIdOccupied: when the row id is already stored.
        """
        if spring.id in self.items:
            raise SpringIdOccupied("save", spring.id)
        self.items[spring.id] = spring

    def replace(self, spring: BobbinSpring | StripSpring) -> None:
        """Overwrites non-id fields of an existing spring.

        :param spring: full spring value including id.

        :raises SpringNotFound: when the row is missing.
        """
        if spring.id not in self.items:
            raise SpringNotFound("replace", spring.id)
        self.items[spring.id] = spring

    def delete(self, spring_id: SpringID) -> None:
        """Removes the spring with this id.

        :param spring_id: id of the spring.

        :raises SpringNotFound: when the row is missing.
        """
        if spring_id not in self.items:
            raise SpringNotFound("delete", spring_id)
        del self.items[spring_id]


@dataclass
class InMemorySheetRepository:
    """In Memory Sheet Repository.
    """
    items: dict[SheetID, Sheet] = field(default_factory=dict)
    _next_id: int = 0

    def take(self, sheet_id: SheetID) -> Sheet:
        """Handles take.

        :param sheet_id: id of the sheet.

        :raises SheetNotFound: when the operation fails.

        :return: the Sheet result.
        """
        try:
            return self.items[sheet_id]
        except KeyError as exc:
            raise SheetNotFound("take", sheet_id) from exc

    def take_all(self) -> tuple[Sheet, ...]:
        """Handles take all.

        :return: the tuple[Sheet, ...] result.
        """
        return tuple(
            self.items[sheet_id]
            for sheet_id in sorted(self.items, key=lambda item: item.value)
        )

    def next_id(self) -> SheetID:
        """Returns the next sheet id, skipping occupied keys.

        :return: the SheetID result.
        """
        while True:
            sheet_id = SheetID(self._next_id)
            self._next_id += 1
            if sheet_id not in self.items:
                return sheet_id

    def save(self, sheet: Sheet) -> None:
        """Stores the sheet under its id.

        :param sheet: the sheet.

        :raises SheetIdOccupied: when the operation fails.
        """
        if sheet.id in self.items:
            raise SheetIdOccupied("save", sheet.id)
        self.items[sheet.id] = sheet

    def replace(self, sheet: Sheet) -> None:
        """Replaces the replace.

        :param sheet: the sheet.

        :raises SheetNotFound: when the operation fails.
        """
        if sheet.id not in self.items:
            raise SheetNotFound("replace", sheet.id)
        self.items[sheet.id] = sheet

    def delete(self, sheet_id: SheetID) -> None:
        """Deletes the delete.

        :param sheet_id: id of the sheet.

        :raises SheetNotFound: when the operation fails.
        """
        if sheet_id not in self.items:
            raise SheetNotFound("delete", sheet_id)
        del self.items[sheet_id]

    def distinct_paper_types(self) -> tuple[str, ...]:
        """Handles distinct paper types.

        :return: the tuple[str, ...] result.
        """
        values = {sheet.paper.type.value for sheet in self.items.values()}
        return tuple(sorted(values))

    def distinct_paper_densities(self) -> tuple[int, ...]:
        """Handles distinct paper densities.

        :return: the tuple[int, ...] result.
        """
        values = {sheet.paper.density.value for sheet in self.items.values()}
        return tuple(sorted(values))


@dataclass
class InMemoryPrinterRepository:
    """In Memory Printer Repository.
    """
    items: dict[PrinterID, Printer] = field(default_factory=dict)
    _next_id: int = 0

    def take(self, printer_id: PrinterID) -> Printer:
        """Handles take.

        :param printer_id: id of the printer.

        :raises PrinterNotFound: when the operation fails.

        :return: the Printer result.
        """
        try:
            return self.items[printer_id]
        except KeyError as exc:
            raise PrinterNotFound("take", printer_id) from exc

    def take_all(self) -> tuple[Printer, ...]:
        """Handles take all.

        :return: the tuple[Printer, ...] result.
        """
        return tuple(
            self.items[printer_id]
            for printer_id in sorted(self.items, key=lambda item: item.value)
        )

    def next_id(self) -> PrinterID:
        """Handles generate id.

        :return: the PrinterID result.
        """
        while True:
            printer_id = PrinterID(self._next_id)
            self._next_id += 1
            if printer_id not in self.items:
                return printer_id

    def save(self, printer: Printer) -> None:
        """Persists the save.

        :param printer: the printer.

        :raises PrinterIdOccupied: when the operation fails.
        """
        if printer.id in self.items:
            raise PrinterIdOccupied("save", printer.id)
        self.items[printer.id] = printer

    def replace(self, printer: Printer) -> None:
        """Replaces the replace.

        :param printer: the printer.

        :raises PrinterNotFound: when the operation fails.
        """
        if printer.id not in self.items:
            raise PrinterNotFound("replace", printer.id)
        self.items[printer.id] = printer

    def delete(self, printer_id: PrinterID) -> None:
        """Deletes the delete.

        :param printer_id: id of the printer.

        :raises PrinterNotFound: when the operation fails.
        """
        if printer_id not in self.items:
            raise PrinterNotFound("delete", printer_id)
        del self.items[printer_id]


@dataclass
class InMemoryPressOperatorRepository:
    """In Memory Press Operator Repository.
    """
    items: dict[PressOperatorID, PressOperator] = field(default_factory=dict)
    _next_id: int = 0

    def take(self, operator_id: PressOperatorID) -> PressOperator:
        """Handles take.

        :param operator_id: id of the operator.

        :raises PressOperatorNotFound: when the operation fails.

        :return: the PressOperator result.
        """
        try:
            return self.items[operator_id]
        except KeyError as exc:
            raise PressOperatorNotFound("take", operator_id) from exc

    def take_all(self) -> tuple[PressOperator, ...]:
        """Handles take all.

        :return: the tuple[PressOperator, ...] result.
        """
        return tuple(
            self.items[operator_id]
            for operator_id in sorted(self.items, key=lambda item: item.value)
        )

    def next_id(self) -> PressOperatorID:
        """Handles generate id.

        :return: the PressOperatorID result.
        """
        while True:
            operator_id = PressOperatorID(self._next_id)
            self._next_id += 1
            if operator_id not in self.items:
                return operator_id

    def save(self, operator: PressOperator) -> None:
        """Persists the save.

        :param operator: the operator.

        :raises PressOperatorIdOccupied: when the operation fails.
        """
        if operator.id in self.items:
            raise PressOperatorIdOccupied("save", operator.id)
        self.items[operator.id] = operator

    def replace(self, operator: PressOperator) -> None:
        """Replaces the replace.

        :param operator: the operator.

        :raises PressOperatorNotFound: when the operation fails.
        """
        if operator.id not in self.items:
            raise PressOperatorNotFound("replace", operator.id)
        self.items[operator.id] = operator

    def delete(self, operator_id: PressOperatorID) -> None:
        """Deletes the delete.

        :param operator_id: id of the operator.

        :raises PressOperatorNotFound: when the operation fails.
        """
        if operator_id not in self.items:
            raise PressOperatorNotFound("delete", operator_id)
        del self.items[operator_id]


@dataclass
class InMemoryLaminatorRepository:
    """In Memory Laminator Repository.
    """
    items: dict[LaminatorID, Laminator] = field(default_factory=dict)
    _next_id: int = 0

    def take(self, laminator_id: LaminatorID) -> Laminator:
        """Handles take.

        :param laminator_id: id of the laminator.

        :raises LaminatorNotFound: when the operation fails.

        :return: the Laminator result.
        """
        try:
            return self.items[laminator_id]
        except KeyError as exc:
            raise LaminatorNotFound("take", laminator_id) from exc

    def take_all(self) -> tuple[Laminator, ...]:
        """Handles take all.

        :return: the tuple[Laminator, ...] result.
        """
        return tuple(
            self.items[laminator_id]
            for laminator_id in sorted(self.items, key=lambda item: item.value)
        )

    def next_id(self) -> LaminatorID:
        """Handles generate id.

        :return: the LaminatorID result.
        """
        while True:
            laminator_id = LaminatorID(self._next_id)
            self._next_id += 1
            if laminator_id not in self.items:
                return laminator_id

    def save(self, laminator: Laminator) -> None:
        """Persists the save.

        :param laminator: the laminator.

        :raises LaminatorIdOccupied: when the operation fails.
        """
        if laminator.id in self.items:
            raise LaminatorIdOccupied("save", laminator.id)
        self.items[laminator.id] = laminator

    def replace(self, laminator: Laminator) -> None:
        """Replaces the replace.

        :param laminator: the laminator.

        :raises LaminatorNotFound: when the operation fails.
        """
        if laminator.id not in self.items:
            raise LaminatorNotFound("replace", laminator.id)
        self.items[laminator.id] = laminator

    def delete(self, laminator_id: LaminatorID) -> None:
        """Deletes the delete.

        :param laminator_id: id of the laminator.

        :raises LaminatorNotFound: when the operation fails.
        """
        if laminator_id not in self.items:
            raise LaminatorNotFound("delete", laminator_id)
        del self.items[laminator_id]


@dataclass
class InMemoryLaminatorOperatorRepository:
    """In Memory Laminator Operator Repository.
    """
    items: dict[LaminatorOperatorID, LaminatorOperator] = field(
        default_factory=dict)
    _next_id: int = 0

    def take(self, operator_id: LaminatorOperatorID) -> LaminatorOperator:
        """Handles take.

        :param operator_id: id of the operator.

        :raises LaminatorOperatorNotFound: when the operation fails.

        :return: the LaminatorOperator result.
        """
        try:
            return self.items[operator_id]
        except KeyError as exc:
            raise LaminatorOperatorNotFound("take", operator_id) from exc

    def take_all(self) -> tuple[LaminatorOperator, ...]:
        """Handles take all.

        :return: the tuple[LaminatorOperator, ...] result.
        """
        return tuple(
            self.items[operator_id]
            for operator_id in sorted(self.items, key=lambda item: item.value)
        )

    def next_id(self) -> LaminatorOperatorID:
        """Handles generate id.

        :return: the LaminatorOperatorID result.
        """
        while True:
            operator_id = LaminatorOperatorID(self._next_id)
            self._next_id += 1
            if operator_id not in self.items:
                return operator_id

    def save(self, operator: LaminatorOperator) -> None:
        """Persists the save.

        :param operator: the operator.

        :raises LaminatorOperatorIdOccupied: when the operation fails.
        """
        if operator.id in self.items:
            raise LaminatorOperatorIdOccupied("save", operator.id)
        self.items[operator.id] = operator

    def replace(self, operator: LaminatorOperator) -> None:
        """Replaces the replace.

        :param operator: the operator.

        :raises LaminatorOperatorNotFound: when the operation fails.
        """
        if operator.id not in self.items:
            raise LaminatorOperatorNotFound("replace", operator.id)
        self.items[operator.id] = operator

    def delete(self, operator_id: LaminatorOperatorID) -> None:
        """Deletes the delete.

        :param operator_id: id of the operator.

        :raises LaminatorOperatorNotFound: when the operation fails.
        """
        if operator_id not in self.items:
            raise LaminatorOperatorNotFound("delete", operator_id)
        del self.items[operator_id]


@dataclass
class InMemoryCutterRepository:
    """In Memory Cutter Repository.
    """
    items: dict[CutterID, Cutter] = field(default_factory=dict)
    _next_id: int = 0

    def take(self, cutter_id: CutterID) -> Cutter:
        """Handles take.

        :param cutter_id: id of the cutter.

        :raises CutterNotFound: when the operation fails.

        :return: the Cutter result.
        """
        try:
            return self.items[cutter_id]
        except KeyError as exc:
            raise CutterNotFound("take", cutter_id) from exc

    def take_all(self) -> tuple[Cutter, ...]:
        """Handles take all.

        :return: the tuple[Cutter, ...] result.
        """
        return tuple(
            self.items[cutter_id]
            for cutter_id in sorted(self.items, key=lambda item: item.value)
        )

    def next_id(self) -> CutterID:
        """Handles generate id.

        :return: the CutterID result.
        """
        while True:
            cutter_id = CutterID(self._next_id)
            self._next_id += 1
            if cutter_id not in self.items:
                return cutter_id

    def save(self, cutter: Cutter) -> None:
        """Persists the save.

        :param cutter: the cutter.

        :raises CutterIdOccupied: when the operation fails.
        """
        if cutter.id in self.items:
            raise CutterIdOccupied("save", cutter.id)
        self.items[cutter.id] = cutter

    def replace(self, cutter: Cutter) -> None:
        """Replaces the replace.

        :param cutter: the cutter.

        :raises CutterNotFound: when the operation fails.
        """
        if cutter.id not in self.items:
            raise CutterNotFound("replace", cutter.id)
        self.items[cutter.id] = cutter

    def delete(self, cutter_id: CutterID) -> None:
        """Deletes the delete.

        :param cutter_id: id of the cutter.

        :raises CutterNotFound: when the operation fails.
        """
        if cutter_id not in self.items:
            raise CutterNotFound("delete", cutter_id)
        del self.items[cutter_id]


@dataclass
class InMemoryCutterOperatorRepository:
    """In Memory Cutter Operator Repository.
    """
    items: dict[CutterOperatorID, CutterOperator] = field(default_factory=dict)
    _next_id: int = 0

    def take(self, operator_id: CutterOperatorID) -> CutterOperator:
        """Handles take.

        :param operator_id: id of the operator.

        :raises CutterOperatorNotFound: when the operation fails.

        :return: the CutterOperator result.
        """
        try:
            return self.items[operator_id]
        except KeyError as exc:
            raise CutterOperatorNotFound("take", operator_id) from exc

    def take_all(self) -> tuple[CutterOperator, ...]:
        """Handles take all.

        :return: the tuple[CutterOperator, ...] result.
        """
        return tuple(
            self.items[operator_id]
            for operator_id in sorted(self.items, key=lambda item: item.value)
        )

    def next_id(self) -> CutterOperatorID:
        """Handles generate id.

        :return: the CutterOperatorID result.
        """
        while True:
            operator_id = CutterOperatorID(self._next_id)
            self._next_id += 1
            if operator_id not in self.items:
                return operator_id

    def save(self, operator: CutterOperator) -> None:
        """Persists the save.

        :param operator: the operator.

        :raises CutterOperatorIdOccupied: when the operation fails.
        """
        if operator.id in self.items:
            raise CutterOperatorIdOccupied("save", operator.id)
        self.items[operator.id] = operator

    def replace(self, operator: CutterOperator) -> None:
        """Replaces the replace.

        :param operator: the operator.

        :raises CutterOperatorNotFound: when the operation fails.
        """
        if operator.id not in self.items:
            raise CutterOperatorNotFound("replace", operator.id)
        self.items[operator.id] = operator

    def delete(self, operator_id: CutterOperatorID) -> None:
        """Deletes the delete.

        :param operator_id: id of the operator.

        :raises CutterOperatorNotFound: when the operation fails.
        """
        if operator_id not in self.items:
            raise CutterOperatorNotFound("delete", operator_id)
        del self.items[operator_id]


@dataclass
class InMemoryDieCutterOperatorRepository:
    """In Memory Die Cutter Operator Repository.
    """
    items: dict[DieCutterOperatorID, DieCutterOperator] = field(
        default_factory=dict,
    )
    _next_id: int = 0

    def take(self, operator_id: DieCutterOperatorID) -> DieCutterOperator:
        """Handles take.

        :param operator_id: id of the operator.

        :raises DieCutterOperatorNotFound: when the operation fails.

        :return: the DieCutterOperator result.
        """
        try:
            return self.items[operator_id]
        except KeyError as exc:
            raise DieCutterOperatorNotFound("take", operator_id) from exc

    def take_all(self) -> tuple[DieCutterOperator, ...]:
        """Handles take all.

        :return: the tuple[DieCutterOperator, ...] result.
        """
        return tuple(
            self.items[operator_id]
            for operator_id in sorted(self.items, key=lambda item: item.value)
        )

    def next_id(self) -> DieCutterOperatorID:
        """Handles generate id.

        :return: the DieCutterOperatorID result.
        """
        while True:
            operator_id = DieCutterOperatorID(self._next_id)
            self._next_id += 1
            if operator_id not in self.items:
                return operator_id

    def save(self, operator: DieCutterOperator) -> None:
        """Persists the save.

        :param operator: the operator.

        :raises DieCutterOperatorIdOccupied: when the operation fails.
        """
        if operator.id in self.items:
            raise DieCutterOperatorIdOccupied("save", operator.id)
        self.items[operator.id] = operator

    def replace(self, operator: DieCutterOperator) -> None:
        """Replaces the replace.

        :param operator: the operator.

        :raises DieCutterOperatorNotFound: when the operation fails.
        """
        if operator.id not in self.items:
            raise DieCutterOperatorNotFound("replace", operator.id)
        self.items[operator.id] = operator

    def delete(self, operator_id: DieCutterOperatorID) -> None:
        """Deletes the delete.

        :param operator_id: id of the operator.

        :raises DieCutterOperatorNotFound: when the operation fails.
        """
        if operator_id not in self.items:
            raise DieCutterOperatorNotFound("delete", operator_id)
        del self.items[operator_id]


@dataclass
class InMemoryReferenceRepository:
    """In-memory reference value catalog."""

    _items: list[Reference] = field(default_factory=list)

    def __init__(self, items: tuple[Reference, ...] = ()) -> None:
        self._items = list(items)

    def all(self) -> tuple[Reference, ...]:
        """Handles all.

        :return: the tuple[Reference, ...] result.
        """
        return tuple(self._items)

    def new(self, reference: Reference) -> None:
        """Persists the reference or rejects a duplicate.

        :param reference: the reference.
        """
        if reference in self._items:
            raise ReferenceAlreadyExists(reference)
        self._items.append(reference)

    def delete(self, reference: Reference) -> None:
        """Removes a matching reference.

        :param reference: the reference.
        """
        for index, item in enumerate(self._items):
            if item == reference:
                del self._items[index]
                return
        raise ReferenceNotFound("delete", reference)
