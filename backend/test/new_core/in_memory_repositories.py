"""In-memory repository stubs for new_core behavior tests."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import ClassVar

from backend.new_core.equipment.cutter import Cutter, CutterID
from backend.new_core.equipment.cutter import (
    CutterIdOccupied,
    CutterNotFound,
)
from backend.new_core.equipment.laminator import Laminator, LaminatorID
from backend.new_core.equipment.laminator import (
    LaminatorIdOccupied,
    LaminatorNotFound,
)
from backend.new_core.equipment.printer import Printer, PrinterID
from backend.new_core.equipment.printer import (
    PrinterIdOccupied,
    PrinterNotFound,
)
from backend.new_core.chroma import (
    Chroma,
    ChromaAlreadyExists,
    ChromaNotFound,
)
from backend.new_core.coating import (
    Coating,
    CoatingAlreadyExists,
    CoatingNotFound,
)
from backend.new_core.edges import (
    Edges,
    EdgesNotFound,
    EdgesTripleExists,
)
from backend.new_core.format import Format, FormatNotFound, FormatTripleExists
from backend.new_core.materials.film import Film, FilmID
from backend.new_core.materials.film import FilmIdOccupied, FilmNotFound
from backend.new_core.materials.spring import Spring, SpringID
from backend.new_core.materials.spring import (
    SpringIdOccupied,
    SpringNotFound,
)
from backend.new_core.materials.sheet import Sheet, SheetID
from backend.new_core.materials.sheet import (
    SheetIdOccupied,
    SheetNotFound,
)
from backend.new_core.order.order import Order, OrderID
from backend.new_core.order.repository import OrderIdOccupied, OrderNotFound
from backend.new_core.personal.cutter_operator import (
    CutterOperator,
    CutterOperatorID,
)
from backend.new_core.personal.cutter_operator import (
    CutterOperatorIdOccupied,
    CutterOperatorNotFound,
)
from backend.new_core.personal.die_cutter_operator import (
    DieCutterOperator,
    DieCutterOperatorID,
)
from backend.new_core.personal.die_cutter_operator import (
    DieCutterOperatorIdOccupied,
    DieCutterOperatorNotFound,
)
from backend.new_core.personal.laminator_operator import (
    LaminatorOperator,
    LaminatorOperatorID,
)
from backend.new_core.personal.laminator_operator import (
    LaminatorOperatorIdOccupied,
    LaminatorOperatorNotFound,
)
from backend.new_core.personal.press_operator import (
    PressOperator,
    PressOperatorID,
)
from backend.new_core.personal.press_operator import (
    PressOperatorIdOccupied,
    PressOperatorNotFound,
)
from backend.new_core.reference.reference import Reference

from backend.new_core.materials.glue import Glue, GlueID
from backend.new_core.materials.glue import GlueIdOccupied, GlueNotFound
from backend.new_core.materials.staple import Staple, StapleID
from backend.new_core.materials.staple import StapleIdOccupied, StapleNotFound
from backend.new_core.equipment.glue_binder import GlueBinder, GlueBinderID
from backend.new_core.equipment.glue_binder import GlueBinderIdOccupied, GlueBinderNotFound
from backend.new_core.equipment.spiral_binder import SpiralBinder, SpiralBinderID
from backend.new_core.equipment.spiral_binder import SpiralBinderIdOccupied, SpiralBinderNotFound
from backend.new_core.equipment.staple_binder import StapleBinder, StapleBinderID
from backend.new_core.equipment.staple_binder import StapleBinderIdOccupied, StapleBinderNotFound
from backend.new_core.personal.glue_operator import GlueOperator, GlueOperatorID
from backend.new_core.personal.glue_operator import GlueOperatorIdOccupied, GlueOperatorNotFound
from backend.new_core.personal.spiral_operator import SpiralOperator, SpiralOperatorID
from backend.new_core.personal.spiral_operator import SpiralOperatorIdOccupied, SpiralOperatorNotFound
from backend.new_core.personal.staple_operator import StapleOperator, StapleOperatorID
from backend.new_core.personal.staple_operator import StapleOperatorIdOccupied, StapleOperatorNotFound
from backend.new_core.reference.repository import (
    ReferenceAlreadyExists,
    ReferenceNotFound,
)

__all__ = [
    "InMemoryOrderRepository",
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
    "InMemoryStapleRepository",
    "InMemoryGlueRepository",
    "InMemoryStapleBinderRepository",
    "InMemoryGlueBinderRepository",
    "InMemorySpiralBinderRepository",
    "InMemoryStapleOperatorRepository",
    "InMemoryGlueOperatorRepository",
    "InMemorySpiralOperatorRepository",
]

@dataclass
class InMemoryValueCatalog[ValueT]:
    """Shared in-memory body for value catalogs (`all` / `new` / `delete`)."""

    _duplicate_error: ClassVar[type[BaseException]]
    _not_found_error: ClassVar[type[BaseException]]

    _items: list[ValueT] = field(default_factory=list)

    def __init__(self, items: tuple[ValueT, ...] = ()) -> None:
        self._items = list(items)

    def all(self) -> tuple[ValueT, ...]:
        """Returns every stored value.

        :return: the tuple[ValueT, ...] result.
        """
        return tuple(self._items)

    def new(self, value: ValueT) -> None:
        """Stores the value or rejects a duplicate.

        :param value: the value.

        :raises BaseException: subclass duplicate error when the value is already stored.
        """
        if value in self._items:
            raise type(self)._duplicate_error(value)
        self._items.append(value)

    def delete(self, value: ValueT) -> None:
        """Removes a matching value.

        :param value: the value.

        :raises BaseException: subclass not-found error when there is no matching row.
        """
        for index, item in enumerate(self._items):
            if item == value:
                del self._items[index]
                return
        raise type(self)._not_found_error("delete", value)


class InMemoryFormatRepository(InMemoryValueCatalog[Format]):
    """In-memory format value catalog."""

    _duplicate_error = FormatTripleExists
    _not_found_error = FormatNotFound


class InMemoryEdgesRepository(InMemoryValueCatalog[Edges]):
    """In-memory edges value catalog."""

    _duplicate_error = EdgesTripleExists
    _not_found_error = EdgesNotFound


class InMemoryChromaRepository(InMemoryValueCatalog[Chroma]):
    """In-memory chroma value catalog."""

    _duplicate_error = ChromaAlreadyExists
    _not_found_error = ChromaNotFound


class InMemoryCoatingRepository(InMemoryValueCatalog[Coating]):
    """In-memory coating value catalog."""

    _duplicate_error = CoatingAlreadyExists
    _not_found_error = CoatingNotFound


class InMemoryReferenceRepository(InMemoryValueCatalog[Reference]):
    """In-memory reference value catalog."""

    _duplicate_error = ReferenceAlreadyExists
    _not_found_error = ReferenceNotFound


@dataclass
class InMemoryOrderRepository:
    """Stores orders in a dict."""

    orders: dict[OrderID, Order] = field(default_factory=dict)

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
        """Peeks the next free order id without reserving it.

        :return: the OrderID result.
        """
        if not self.orders:
            return OrderID(0)
        return OrderID(max(order_id.value for order_id in self.orders) + 1)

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
class InMemoryEntityCatalog[IdT, EntityT]:
    """Shared in-memory body for entity catalogs."""

    _id_type: ClassVar[type]
    _occupied_error: ClassVar[type[BaseException]]
    _not_found_error: ClassVar[type[BaseException]]

    items: dict[IdT, EntityT] = field(default_factory=dict)
    _next_id: int = 0

    def __init__(self, items: dict[IdT, EntityT] | None = None) -> None:
        self.items = dict(items) if items else {}
        self._next_id = 0

    def take(self, entity_id: IdT) -> EntityT:
        """Returns the entity with this id.

        :param entity_id: id of the row.

        :raises BaseException: subclass not-found error when the row is missing.

        :return: the stored entity.
        """
        try:
            return self.items[entity_id]
        except KeyError as exc:
            raise self._not_found_error("take", entity_id) from exc

    def take_all(self) -> tuple[EntityT, ...]:
        """Returns every stored entity sorted by id.

        :return: the tuple[EntityT, ...] result.
        """
        return tuple(
            self.items[key]
            for key in sorted(self.items, key=lambda item: item.value)
        )

    def next_id(self) -> IdT:
        """Returns the next id, skipping occupied keys.

        :return: the IdT result.
        """
        while True:
            new_id = self._id_type(self._next_id)
            self._next_id += 1
            if new_id not in self.items:
                return new_id

    def save(self, entity: EntityT) -> None:
        """Stores the entity under its id.

        :param entity: the row.

        :raises BaseException: subclass occupied error when the id is already stored.
        """
        if entity.id in self.items:
            raise self._occupied_error("save", entity.id)
        self.items[entity.id] = entity

    def replace(self, entity: EntityT) -> None:
        """Overwrites an existing entity.

        :param entity: full value including id.

        :raises BaseException: subclass not-found error when the row is missing.
        """
        if entity.id not in self.items:
            raise self._not_found_error("replace", entity.id)
        self.items[entity.id] = entity

    def delete(self, entity_id: IdT) -> None:
        """Removes the entity with this id.

        :param entity_id: id of the row.

        :raises BaseException: subclass not-found error when the row is missing.
        """
        if entity_id not in self.items:
            raise self._not_found_error("delete", entity_id)
        del self.items[entity_id]


class InMemoryFilmRepository(InMemoryEntityCatalog[FilmID, Film]):
    """In-memory film entity catalog."""

    _id_type = FilmID
    _occupied_error = FilmIdOccupied
    _not_found_error = FilmNotFound

    def distinct_film_densities(self) -> tuple[int, ...]:
        """Returns sorted distinct film density values.

        :return: the tuple[int, ...] result.
        """
        values = {film.density.value for film in self.items.values()}
        return tuple(sorted(values))


class InMemorySpringRepository(InMemoryEntityCatalog[SpringID, Spring]):
    """In-memory spring entity catalog."""

    _id_type = SpringID
    _occupied_error = SpringIdOccupied
    _not_found_error = SpringNotFound


class InMemorySheetRepository(InMemoryEntityCatalog[SheetID, Sheet]):
    """In-memory sheet entity catalog."""

    _id_type = SheetID
    _occupied_error = SheetIdOccupied
    _not_found_error = SheetNotFound

    def distinct_paper_types(self) -> tuple[str, ...]:
        """Returns sorted distinct paper type names.

        :return: the tuple[str, ...] result.
        """
        values = {sheet.paper.type.value for sheet in self.items.values()}
        return tuple(sorted(values))

    def distinct_paper_densities(self) -> tuple[int, ...]:
        """Returns sorted distinct paper density values.

        :return: the tuple[int, ...] result.
        """
        values = {sheet.paper.density.value for sheet in self.items.values()}
        return tuple(sorted(values))


class InMemoryPrinterRepository(InMemoryEntityCatalog[PrinterID, Printer]):
    """In-memory printer entity catalog."""

    _id_type = PrinterID
    _occupied_error = PrinterIdOccupied
    _not_found_error = PrinterNotFound


class InMemoryPressOperatorRepository(
    InMemoryEntityCatalog[PressOperatorID, PressOperator],
):
    """In-memory press operator entity catalog."""

    _id_type = PressOperatorID
    _occupied_error = PressOperatorIdOccupied
    _not_found_error = PressOperatorNotFound


class InMemoryLaminatorRepository(InMemoryEntityCatalog[LaminatorID, Laminator]):
    """In-memory laminator entity catalog."""

    _id_type = LaminatorID
    _occupied_error = LaminatorIdOccupied
    _not_found_error = LaminatorNotFound


class InMemoryLaminatorOperatorRepository(
    InMemoryEntityCatalog[LaminatorOperatorID, LaminatorOperator],
):
    """In-memory laminator operator entity catalog."""

    _id_type = LaminatorOperatorID
    _occupied_error = LaminatorOperatorIdOccupied
    _not_found_error = LaminatorOperatorNotFound


class InMemoryCutterRepository(InMemoryEntityCatalog[CutterID, Cutter]):
    """In-memory cutter entity catalog."""

    _id_type = CutterID
    _occupied_error = CutterIdOccupied
    _not_found_error = CutterNotFound


class InMemoryCutterOperatorRepository(
    InMemoryEntityCatalog[CutterOperatorID, CutterOperator],
):
    """In-memory cutter operator entity catalog."""

    _id_type = CutterOperatorID
    _occupied_error = CutterOperatorIdOccupied
    _not_found_error = CutterOperatorNotFound


class InMemoryDieCutterOperatorRepository(
    InMemoryEntityCatalog[DieCutterOperatorID, DieCutterOperator],
):
    """In-memory die cutter operator entity catalog."""

    _id_type = DieCutterOperatorID
    _occupied_error = DieCutterOperatorIdOccupied
    _not_found_error = DieCutterOperatorNotFound


class InMemoryStapleRepository(InMemoryEntityCatalog[StapleID, Staple]):
    """In-memory staple entity catalog."""

    _id_type = StapleID
    _occupied_error = StapleIdOccupied
    _not_found_error = StapleNotFound


class InMemoryGlueRepository(InMemoryEntityCatalog[GlueID, Glue]):
    """In-memory glue entity catalog."""

    _id_type = GlueID
    _occupied_error = GlueIdOccupied
    _not_found_error = GlueNotFound


class InMemoryStapleBinderRepository(
    InMemoryEntityCatalog[StapleBinderID, StapleBinder],
):
    """In-memory staple binder entity catalog."""

    _id_type = StapleBinderID
    _occupied_error = StapleBinderIdOccupied
    _not_found_error = StapleBinderNotFound


class InMemoryGlueBinderRepository(
    InMemoryEntityCatalog[GlueBinderID, GlueBinder],
):
    """In-memory glue binder entity catalog."""

    _id_type = GlueBinderID
    _occupied_error = GlueBinderIdOccupied
    _not_found_error = GlueBinderNotFound


class InMemorySpiralBinderRepository(
    InMemoryEntityCatalog[SpiralBinderID, SpiralBinder],
):
    """In-memory spiral binder entity catalog."""

    _id_type = SpiralBinderID
    _occupied_error = SpiralBinderIdOccupied
    _not_found_error = SpiralBinderNotFound


class InMemoryStapleOperatorRepository(
    InMemoryEntityCatalog[StapleOperatorID, StapleOperator],
):
    """In-memory staple operator entity catalog."""

    _id_type = StapleOperatorID
    _occupied_error = StapleOperatorIdOccupied
    _not_found_error = StapleOperatorNotFound


class InMemoryGlueOperatorRepository(
    InMemoryEntityCatalog[GlueOperatorID, GlueOperator],
):
    """In-memory glue operator entity catalog."""

    _id_type = GlueOperatorID
    _occupied_error = GlueOperatorIdOccupied
    _not_found_error = GlueOperatorNotFound


class InMemorySpiralOperatorRepository(
    InMemoryEntityCatalog[SpiralOperatorID, SpiralOperator],
):
    """In-memory spiral operator entity catalog."""

    _id_type = SpiralOperatorID
    _occupied_error = SpiralOperatorIdOccupied
    _not_found_error = SpiralOperatorNotFound