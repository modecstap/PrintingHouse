# DDD-02: каталоги как сущности с жизненным циклом — план реализации

## Summary

Закрыть каталожные сущности материалов, станков и операторов по образцу `Order`: поля только через свойства, изменение методом после `take`, равенство по id, фабрика `new` / `rehydrate`, загрузка из SQL через `rehydrate`. HTTP replace передаёт значения и id, не собирает сущность. Смена типа плёнки и пружины на replace запрещена. Затронуты `backend/new_core/materials`, `equipment`, `personal`, соответствующие `backend/server/*/mapping.py` и `routes.py`, `backend/storage/*/repository.py`.

## Conventions and overrides

### Conventions

- Образец сущности: `Order` в `backend/new_core/order/order.py` (поля `_…` + свойства без setter, конструктор без инвариантов рождения, `replace`, `mark_corrupt` / `is_corrupt`, `__eq__` только по id, без `__hash__`).
- Образец фабрики: `OrderFactory` в `backend/new_core/order/factory.py`. `new` берёт id из `repository.next_id()`, проверяет инварианты рождения, не вызывает `rehydrate`. `rehydrate` — **classmethod**: не генерирует id, не вызывает `new`, не чинит значения, при нарушенном инварианте рождения ставит `mark_corrupt()` и отдаёт объект.
- Документы: `.agents/docs/backend/DDD/Сущность.md`, `.agents/docs/backend/DDD/Фабрика.md`, `.agents/docs/backend/DDD/Инвариант.md`, `.agents/docs/backend/DDD/Сервис приложения.md`.
- Имена: `create` на фабрике переименовать в `new`. HTTP JSON, пути, DTO и имена сервисов `*Catalog` не менять (DDD-05). Методы `take_all`, `distinct_*`, `repository.replace`, `FOR UPDATE` не трогать (DDD-04). `FilmCatalog._ensure_coating_stored` оставить (DDD-04).
- Идентификаторы (`GlueID`, `SheetID`, …) остаются frozen dataclass. Значения (`Money`, `Paper`, `Format`, `FilmDensity`, `PrinterPrices`, `Coating`) по-прежнему создаются конструктором.
- Имя при `new` и `replace`: `stripped_required_name` из `backend/new_core/name.py`, **кроме пружин** — у них оставить `_canonical_spring_name` и тексты `"имя не задано"` / subject `BobbinSpring` / `StripSpring`. Subject у остальных не менять (`"glue"`, `"printer"`, `"press operator"`, …). У плёнки имя раньше не проверялось: `stripped_required_name(name, "RollFilm")` / `"PacketFilm"` в `new` и `replace` соответствующего подкласса.
- `rehydrate` имя не strip-ает. Пустое или пробельное имя → собрать как в строке и `mark_corrupt()`.
- Вложенные значения на загрузке по-прежнему сами себя проверяют. Строка с `density <= 0` по-прежнему падает в `FilmDensity(...)`, не доходя до `mark_corrupt`. Это граница значения, не DDD-02.
- `is_corrupt` в HTTP не выставлять. Лог на corrupt не добавлять (как у заказа).
- Python: публичные методы с purpose + `:param` / `:raises` / `:return` как в `.agents/docs/backend/code/reference.md`.
- Тесты: имена `test_*` в `backend/test`, существующие файлы править, новые только если некуда вписать. После равенства по id круговые проверки каталога **не** сводить к `loaded == entity`. Полный набор `mark_corrupt` / `new` / `replace` писать для клея; для плёнки и пружины — имя, тип и плотность; для остальных — не копировать те же кейсы двадцать раз, хватает контракта репозитория и существующих HTTP-тестов.
- Валидация: `python -m pytest backend/test`. Фронт в этом тикете не менять.

### Overrides

- Тикет, AC «наблюдаемое поведение HTTP … сохраняется» допускал PUT плёнки/пружины с другим `kind` (mapping собирал другой подкласс с тем же id; форма справочника шлёт `kind`). Стало: смена типа на replace запрещена, `InvalidInput` → HTTP 422. Источник: решение владельца при плане. `RollFilm` / `PacketFilm` / `BobbinSpring` / `StripSpring` остаются отдельными классами.
- `Laminator.kind` — поле одной сущности, не смена класса. Replace ламинатора по-прежнему может сменить `kind`. Источник: вопрос плана был про подклассы плёнки и пружины.
- Фронт справочника (`frontend/src/components/references/catalog-defs.js`) в скоупе нет. Селект типа при правке строки остаётся; PUT с другим `kind` теперь 422.
- Тикет, Findings `save_*`: методов нет у листа, плёнки и пружины; у остальных вызывающих в проде нет. Стало: удалить `save_*` с сервисов и с фейков HTTP, не оставлять «внутренний» обход фабрики.
- Тикет не фиксировал форму проверки типа. Стало: `replace` подкласса принимает `kind` (и format/length как в write DTO); несовпадение типа — инвариант перехода на сущности, сервис без `if` по подклассу.
- Тикет, Scope не называет `backend/test/**`. Стало: правка тестов обязательна, иначе контракт `test_entity_repository.py` после равенства по id перестаёт проверять поля.

## Catalog entity shape

Повторять этот каркас для каждой сущности ниже. Не вводить общий базовый класс каталога.

Класс больше не frozen dataclass. ID-тип рядом не трогать.

```python
class Glue:
    def __init__(self, id: GlueID, name: str, price: Money) -> None:
        self._id = id
        self._name = name
        self._price = price
        self._corrupt = False

    @property
    def id(self) -> GlueID: ...
    @property
    def name(self) -> str: ...
    @property
    def price(self) -> Money: ...
    @property
    def is_corrupt(self) -> bool: ...

    def replace(self, name: str, price: Money) -> None:
        self._name = stripped_required_name(name, "glue")
        self._price = price

    def mark_corrupt(self) -> None:
        self._corrupt = True

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Glue):
            return NotImplemented
        return self.id == other.id
```

Фабрика:

```python
def new(self, name: str, price: Money) -> Glue:
    name = stripped_required_name(name, "glue")
    return Glue(id=self._store.next_id(), name=name, price=price)

@classmethod
def rehydrate(cls, id: GlueID, name: str, price: Money) -> Glue:
    glue = Glue(id=id, name=name, price=price)
    if not name.strip():
        glue.mark_corrupt()
    return glue
```

Сервис replace (после `take`, не сборка с тем же id):

```python
def replace_glue(self, entity_id: GlueID, name: str, price: Money) -> None:
    entity = self._store.take(entity_id)
    entity.replace(name, price)
    self._store.replace(entity)
```

`create_*` зовёт `factory.new` + `save`, как сейчас `create` + `save`. Удалить `save_glue` и все прочие `save_*`.

HTTP: route передаёт id из URL и поля из уже существующего `*_from_write_dto`. Функции `*_replace_from_dto` удалить. Если `*_from_dto` существует только чтобы затем подменить id (`printer_from_dto`, `press_operator_from_dto` и аналоги), удалить вместе с replace-mapping.

SQL `take` / `take_all`: `Factory.rehydrate(...)`, не `Entity(...)`. In-memory репозитории по-прежнему хранят объект в dict и отдают его как есть; `rehydrate` им не нужен.

## Steps

### 1. Клей как образец жизненного цикла

**What.** Закрыть `Glue`, дать фабрике `new`/`rehydrate`, сервису replace через `take` + метод, HTTP без конструктора, SQL через `rehydrate`. Сразу починить контракт репозитория: сравнение после take/replace по снимку полей, не через `==`.

**Where.**
- `backend/new_core/materials/glue/glue.py`
- `backend/new_core/materials/glue/factory.py`
- `backend/new_core/materials/glue/service.py`
- `backend/server/materials/glue/mapping.py`, `routes.py`
- `backend/storage/materials/glue/repository.py` (`_from_row` сейчас `Glue(...)` в `repository.py:117-121`)
- `backend/test/repository_contracts/test_entity_repository.py`
- `backend/test/repository_contracts/entity_cases.py`
- `backend/test/new_core/test_catalog_name.py` (позже для принтера; для клея кейс имени — сюда или в `test_catalog_factories.py`)

**How.** Каркас из раздела Catalog entity shape. `GlueFactory.create` → `new`. `GlueCatalog.save_glue` удалить. `create_glue` зовёт `new`. `replace_glue(entity_id, name, price)`: `take` → `replace` → `store.replace`.

`glue_replace_from_dto` удалить. `PUT /glues/{id}`: `name, price = glue_from_write_dto(body)` затем `service.replace_glue(GlueID(glue_id), name, price)`.

`SqlGlueRepository._from_row` → `GlueFactory.rehydrate(entity_id, row.name, Money(row.price))`.

Контракт репозитория: у `EntityCase` поле `snapshot: Callable[[Any], tuple]`. `_case` и `_salary_operator_case` принимают snapshot. Для клея: `(g.id, g.name, g.price)`. Для остальных кейсов — кортеж публичных полей, которых хватает отличить `first` от `updated_first` (имя, цена/зарплата/startup, у листа paper+format, у плёнки type+name+price+density+coating+format, у пружины type+name+price+diameter+length, у принтера name+prices, у резака name+max_stack, у ламинатора name+startup+kind).

В `test_entity_repository.py`:
- `test_save_then_take_returns_same_entity`: `assert case.snapshot(repo.take(case.first.id)) == case.snapshot(case.first)`
- `test_replace_updates_stored_entity`: то же с `updated_first`
- `test_take_all_returns_entities_in_ascending_id_order`: сравнивать кортежи `snapshot`
- `test_delete_removes_entity_and_allows_id_reuse_on_save`: `take` после повторного `save` тоже через `snapshot`

`loaded == case.first` после равенства по id не доказывает, что поля записались.

Тесты клея (минимум, в существующем файле фабрик или новом `backend/test/new_core/test_glue.py`, если некуда):
- `new` отвергает пустое имя тем же текстом, что сейчас даёт конструктор через `stripped_required_name(..., "glue")`
- `replace` меняет имя и цену, id тот же
- два `Glue` с одним id равны при разных именах; с разными id не равны при одинаковых полях
- `rehydrate` с `"   "` не поднимает, ставит `is_corrupt`, имя как в аргументе
- `rehydrate` не вызывает выдачу `next_id`

Фикстуры и прочие тесты, которые пишут `Glue(...)` с валидным именем (`test_binding_material.py`, `entity_cases`, `order_seed`), конструктор оставляют: он больше не проверяет имя.

**Depends on.** —

### 2. Остальные простые каталоги с именем и одним денежным полем

**What.** Тот же каркас, что у клея, без новой абстракции.

**Where.** Сущность, `factory.py`, `service.py`, `server/.../mapping.py` + `routes.py`, `storage/.../repository.py` для каждой строки.

| Сущность | Replace args | Subject имени | save_* удалить | SQL загрузка |
|---|---|---|---|---|
| `Staple` | `name, price` | `"staple"` | `save_staple` | `backend/storage/materials/staple/repository.py` `_from_row` |
| `GlueBinder` | `name, startup` | `"glue_binder"` | `save_glue_binder` | `backend/storage/equipment/glue_binder/repository.py` `take`/`take_all` |
| `StapleBinder` | `name, startup` | `"staple_binder"` | `save_staple_binder` | `backend/storage/equipment/staple_binder/repository.py` |
| `SpiralBinder` | `name, startup` | `"spiral_binder"` | `save_spiral_binder` | `backend/storage/equipment/spiral_binder/repository.py` |
| `PressOperator` | `name, salary_by_operation` | `"press operator"` | `save_press_operator` | `backend/storage/personal/press_operator/repository.py:46-50` и `take_all` |
| `CutterOperator` | то же | `"cutter operator"` | `save_cutter_operator` | `.../cutter_operator/repository.py` |
| `DieCutterOperator` | то же | `"die cutter operator"` | `save_die_cut_operator` | `.../die_cutter_operator/repository.py` |
| `LaminatorOperator` | то же | `"laminator operator"` | `save_laminator_operator` | `.../laminator_operator/repository.py` |
| `GlueOperator` | то же | как сейчас в `stripped_required_name` | `save_glue_operator` | `.../glue_operator/repository.py:47-51` |
| `StapleOperator` | то же | как сейчас | `save_staple_operator` | `.../staple_operator/repository.py` |
| `SpiralOperator` | то же | как сейчас | `save_spiral_operator` | `.../spiral_operator/repository.py` |

**How.** Копировать клей. `__eq__` сравнивает `isinstance(other, ThisClass)` и id. У операторов `take` и `take_all` сейчас дублируют конструктор: оба зовут `rehydrate`. Имена `save_die_cut_operator` / `replace_die_cut_operator` не переименовывать (DDD-05).

HTTP операторов: `press_operator_from_dto` + `press_operator_replace_from_dto` удалить; route зовёт `replace_press_operator(PressOperatorID(id), name, salary)` из полей DTO (разбор money как в `press_operator_from_dto` сейчас: `backend/server/personal/press_operator/mapping.py:15-30`). Если после удаления replace-mapping не остаётся функций, кроме to-dto, файл mapping оставить только для to-dto либо перенести разбор write в route по тому же шаблону, что `glue_from_write_dto`. Предпочтительно: маленький `press_operator_from_write_dto(dto) -> tuple[str, Money]`, без id.

Фейки в `backend/test/server/catalog_http.py`: `replace_*` принимают id+поля, `last_replace_*` — кортеж значений, не сущность. Удалить `save_printer` / `save_press_operator` с фейков. HTTP-тесты `test_staff_http.py`, `test_equipment_http.py`, `test_materials_http.py`: ассерты `last_replace_* == Entity(...)` заменить на кортеж полей.

`factory.create` → `new` в `backend/test/new_core/test_catalog_factories.py` (принтер и оператор в этом шаге, если уже закрыты; иначе в шаге 3).

**Depends on.** 1 (снимок в `EntityCase` уже есть).

### 3. Лист, резак, принтер, ламинатор

**What.** Тот же жизненный цикл; отличия только в полях и инвариантах.

**Where.** `backend/new_core/materials/sheet/`, `backend/new_core/equipment/{cutter,printer,laminator}/`, их HTTP mapping/routes и SQL repository.

**How.**

**Sheet.** Нет имени. `replace(self, paper: Paper, format: Format) -> None` без `stripped_required_name`. `new(paper, format)` без проверки имени. `rehydrate` всегда отдаёт объект, `mark_corrupt` не ставит: инвариантов рождения у листа нет, проверка бумаги/формата живёт в значениях. `SheetCatalog.replace_sheet(sheet_id, paper, format)`. `sheet_replace_from_dto` и неиспользуемый `sheet_from_read_dto` (`backend/server/materials/sheet/mapping.py:44-66`) удалить. `PUT` как create: `sheet_from_write_dto` + id. SQL `_sheet_from_row` (`storage/materials/sheet/repository.py:157-177`) → `SheetFactory.rehydrate`. `__eq__` по `SheetID`.

**Cutter.** `replace(name, max_stack)`. В `new` и `replace`: `stripped_required_name(name, "cutter")` и те же две проверки стопы, что сейчас в `__post_init__` (`cutter.py:49-58`): `< 0` и `== 0`, те же тексты. Конструктор проверки не делает. `rehydrate`: corrupt если `not name.strip()` или `max_stack <= 0`; стопу и имя не чинить. `save_cutter` удалить.

**Printer.** `replace(name, prices: PrinterPrices)`. Имя через `stripped_required_name(..., "printer")`. `PrinterPrices` не трогать. `save_printer` удалить. `printer_from_dto` / `printer_replace_from_dto` удалить; оставить `printer_from_write_dto` → `replace_printer(PrinterID, name, prices)`. SQL `_printer_from_row` (`storage/equipment/printer/repository.py:112-130`) → `PrinterFactory.rehydrate`. Тест `test_printer_rejects_blank_name` в `test_catalog_name.py`: вызывать `PrinterFactory.new` (in-memory repo) и `printer.replace`, не конструктор. Конструктор с `"   "` для `rehydrate` допустим.

**Laminator.** Один класс, `replace(name, startup, kind: LaminateKind)`. `kind` **можно** сменить: это поле, не подкласс. `save_laminator` удалить. `rehydrate` corrupt только по пустому имени. SQL `_laminator_from_row` → `LaminatorFactory.rehydrate`.

**Depends on.** 1.

### 4. Плёнка: подклассы, имя, плотность-значение, запрет смены типа

**What.** `RollFilm` / `PacketFilm` закрыть как сущности; `FilmFactory.new` принимает `FilmDensity`; имя проверяется; replace после `take` не меняет подкласс.

**Where.** `backend/new_core/materials/film/film.py`, `factory.py`, `service.py`; `backend/server/materials/film/mapping.py`, `routes.py`; `backend/storage/materials/film/repository.py`; `backend/test/new_core/test_film.py`, `test_film_catalog.py`, `test_catalog_factories.py`; HTTP фейк фильма.

**How.** `Film` остаётся ABC с `kind: ClassVar` на подклассах. Общие поля и `__eq__` по `FilmID` (`isinstance(other, Film)`), `mark_corrupt`, свойства без setter — на базе, чтобы не дублировать в двух подклассах. Подклассы больше не dataclass.

`replace` на каждом подклассе, одна сигнатура, чтобы сервис не ветвился:

```python
def replace(
    self,
    name: str,
    price: Money,
    density: FilmDensity,
    coating: Coating,
    kind: LaminateKind,
    format: Format | None = None,
) -> None: ...
```

`RollFilm.replace`: если `kind is not LaminateKind.ROLL` → `InvalidInput("RollFilm", "нельзя сменить тип плёнки")`; если `format is not None` → тот же текст, что сейчас в фабрике (`"у рулонной плёнки не должно быть формата"`); иначе `stripped_required_name(name, "RollFilm")` и присвоить name/price/density/coating.

`PacketFilm.replace`: если `kind is not PACKET` → `InvalidInput("PacketFilm", "нельзя сменить тип плёнки")`; если `format is None` → `"у пакетной плёнки должен быть формат"`; иначе strip имени с subject `"PacketFilm"` и присвоить в том числе `format`.

Формулы `material_cost` / `work_cost` / `covers_target` не менять. `isinstance(..., PacketFilm)` в `backend/new_core/operations/laminate/compatibility.py` оставить.

`FilmFactory.new(name, price, density: FilmDensity, coating, kind, format=None)`: не принимать `int`. Внутри **не** вызывать `FilmDensity(density)`. Выбор подкласса и проверки kind/format как сейчас в `create` (`factory.py:54-81`), плюс strip имени. Id из `self._films.next_id()`.

`FilmFactory.rehydrate` classmethod с теми же аргументами, без `next_id` и без `new`:
- `kind is ROLL`: собрать `RollFilm` (format из строки **не** класть в объект). Corrupt если `not name.strip()` **или** `format is not None`.
- иначе: собрать `PacketFilm`. Если `format is None`, подставить `Format("", 0, 0)` только чтобы объект собрался, и `mark_corrupt()`. Corrupt также если `not name.strip()`. Это не смена типа и не путь `new`.

SQL `_film_from_row` (`repository.py:150-188`): больше не вызывает `RollFilm`/`PacketFilm` и не поднимает `InvalidInput` на пакет без формата. Собрать `Coating`, `Money`, `FilmDensity` как сейчас, затем `FilmFactory.rehydrate(...)`. `kind` из `LaminateKind(row.kind)` либо сравнение с `.value` как сейчас. Пакетный формат: если колонки имени/ширины/высоты не все заданы, передать `format=None` в `rehydrate`.

`FilmCatalog.create_film`: параметр `density: FilmDensity` (не `int`). `replace_film(film_id, name, price, density, coating, kind, format=None)`: `_ensure_coating_stored(coating)`; `film = take(film_id)`; `film.replace(...)`; `self._films.replace(film)`. Не принимать готовую сущность.

HTTP: `film_from_write_dto` возвращает `FilmDensity(dto.density)` вместо голого `int`. `film_replace_from_dto` удалить. `create_film` / `replace_film` в routes передают уже `FilmDensity`. `film_to_read_dto` по-прежнему ветвится по `isinstance` Roll/Packet и отдаёт `density=film.density.value`.

`test_film_catalog.py`: `create_film(..., FilmDensity(25), ...)`; `replace_film` больше не передаёт собранный `RollFilm` — id и поля. Добавить один тест: создать ROLL, `replace_film` с `kind=PACKET` → `InvalidInput` match `нельзя сменить тип`, в сторе остаётся `RollFilm`.

`test_catalog_factories.py`: `new(..., FilmDensity(50), ...)`; переименовать `create` → `new`.

`test_film.py`: конструктор с валидным именем для формул цены оставить. Пустое имя — через `new`/`replace`, не конструктор.

**Depends on.** 1.

### 5. Пружина: тот же запрет смены типа

**What.** `BobbinSpring` / `StripSpring` закрыть; `new`/`rehydrate`; replace после `take` не меняет подкласс.

**Where.** `backend/new_core/materials/spring/`; `backend/server/materials/spring/`; `backend/storage/materials/spring/repository.py`; `backend/test/new_core/test_spring.py`, `test_catalog_factories.py`.

**How.** Как плёнка. `__eq__` по `SpringID` через `isinstance(other, Spring)`. Имя — `_canonical_spring_name`, не `stripped_required_name`. Диаметр и длина полоски — те же проверки и тексты, что сейчас в `__post_init__` (`spring.py:80-96`, `109-157`), в `new` и `replace`, не в конструкторе.

`BobbinSpring.replace(name, price, kind, length, diameter)`: `kind is not BOBBIN` → `InvalidInput("BobbinSpring", "нельзя сменить тип пружины")`; `length is not None` → существующий `"у бабины не должно быть длины"`; иначе имя, цена, диаметр.

`StripSpring.replace(...)`: `kind is not STRIP` → `"нельзя сменить тип пружины"`; `length is None` → `"у полоски должна быть длина"`; иначе имя, цена, длина, диаметр.

`SpringFactory.new` — переименовать `create`, проверки как сейчас плюс имя/диаметр/длина на пути рождения.

`rehydrate`:
- BOBBIN: собрать `BobbinSpring` без `length`. Corrupt если пустое имя, `diameter <= 0`, или `length is not None`.
- STRIP: если `length is None`, собрать с `length=0` и `mark_corrupt()` (сейчас `_spring_from_row` бросает `InvalidInput`, `repository.py:151-155`). Corrupt также если пустое имя, `length <= 0`, `diameter <= 0`.

SQL `_spring_from_row` → `SpringFactory.rehydrate`. Сервис `replace_spring(spring_id, name, price, kind, length, diameter)`: take → `spring.replace(...)` → `replace`. `spring_replace_from_dto` удалить; `spring_from_write_dto` уже отдаёт нужный кортеж (`mapping.py:58-69`).

Тесты `test_spring.py`: отказ пустого имени, неположительного диаметра/длины — через `new` и `replace`. Формулы `material_for_length` по-прежнему на собранном объекте с валидными полями (конструктор без проверок). Один тест смены типа: бабина, replace с `STRIP` → `InvalidInput`, в сторе остаётся `BobbinSpring`.

**Depends on.** 1, 4 (тот же приём с `kind` в `replace`).

### 6. Добить тесты и вызовы `create`

**What.** Все `factory.create` переименовать в `new`. HTTP-фейки и ассерты replace привести к id+полям. Покрыть rehydrate клея (уже в шаге 1), плёнки (пакет без формата → corrupt, не исключение) и пружины (полоска без длины → corrupt).

**Where.** `backend/test/new_core/test_catalog_factories.py`; `backend/test/server/catalog_http.py` и `test_*_http.py`; при необходимости узкий тест SQL-загрузки в `backend/test/storage/` рядом с существующими catalog-тестами, без нового фреймворка.

**How.** Не добавлять по файлу `test_*_rehydrate.py` на каждую сущность. Клей — полный набор шага 1. Плёнка и пружина — имя, тип, плотность/диаметр, corrupt-сборка. Остальные сущности закрывает `test_entity_repository.py` через `snapshot` плюс существующие HTTP create/replace/delete.

Проверить, что ни один `backend/server/**/mapping.py` из скоупа больше не вызывает конструктор каталожной сущности на пути replace. `sheet_from_read_dto` / `*_replace_from_dto` отсутствуют.

**Depends on.** 1–5.

## Acceptance criteria

- AC-1. У каждой каталожной сущности из списка тикета есть открытые методы изменения. Поля снаружи не пишут. → steps 1–5
- AC-2. Замена в каталоге идёт методом сущности после `take`, а не сборкой нового объекта с тем же id. → steps 1–5
- AC-3. HTTP mapping для замены передаёт значения и id. Он не вызывает конструктор сущности. → steps 1–5, 6
- AC-4. Сервис каталога не принимает готовую сущность на замену и не сохраняет сущность в обход фабрики. → steps 1–5
- AC-5. Равенство сущностей каталога считается по id. → steps 1–5; контракт репозитория → step 1
- AC-6. Фабрика каждой каталожной сущности имеет `new` и `rehydrate`. `new` проверяет инварианты рождения, в том числе имя плёнки. Плотность плёнки приходит как `FilmDensity`, не как голый `int`. → steps 1–5
- AC-7. Хранилище поднимает каталожную сущность через `rehydrate`, не через конструктор. Это касается всех операторов. → steps 1–5
- AC-8. `rehydrate` не использует путь `new` и не чинит битую строку молча. → steps 1, 4, 5
- AC-9. Наблюдаемое поведение HTTP каталогов для корректных данных сохраняется: создание, чтение, замена, удаление. Смена типа плёнки/пружины на PUT больше не считается корректной (override). → steps 1–6; ручная проверка фронта не входит, HTTP-тесты бэкенда

## Decisions log

When a settled decision deviates from or extends this plan, append one line — the decision and its why — to `DDD-02-catalog-entities.DECISIONS.md` beside this plan, the moment it's settled.

## Tasks

### Group 1 — клей как образец сущности с жизненным циклом

- *Depends on* nothing
- *Try it* `python -m pytest backend/test`; при поднятом стеке — `POST /glues` и `PUT /glues/{id}`

- [x] **1.1 Close Glue lifecycle and repository snapshots** — step 1
  - *Done when* `python -m pytest backend/test` зелёный: контракт репозитория сравнивает `snapshot`, клей закрыт (`new` / `rehydrate` / `replace` после `take`, SQL через `rehydrate`, HTTP без конструктора)
  - *Satisfies* AC-1, AC-2, AC-3, AC-4, AC-5, AC-6, AC-7, AC-8, AC-9 (клей; контракт репозитория — AC-5)
  - *Commit* `refactor(glue): close Glue as entity with new and rehydrate`

### Group 2 — простые каталоги с именем и одним денежным полем

- *Depends on* Group 1

- [ ] **2.1 Close Staple** — step 2 (Staple)
  - *Done when* `python -m pytest backend/test` зелёный; staple копирует каркас клея
  - *Satisfies* AC-1, AC-2, AC-3, AC-4, AC-5, AC-6, AC-7, AC-9 (staple)
  - *Commit* `refactor(staple): close Staple as entity with new and rehydrate`

- [ ] **2.2 Close binder catalogs** — step 2 (GlueBinder, StapleBinder, SpiralBinder)
  - *Done when* `python -m pytest backend/test` зелёный; три binder-а закрыты тем же каркасом
  - *Satisfies* AC-1, AC-2, AC-3, AC-4, AC-5, AC-6, AC-7, AC-9 (binders)
  - *Commit* `refactor(equipment): close binder catalogs as entities`

- [ ] **2.3 Close operator catalogs** — step 2 (семь операторов)
  - *Done when* `python -m pytest backend/test` зелёный; `save_*` операторов нет, HTTP replace — id+поля
  - *Satisfies* AC-1, AC-2, AC-3, AC-4, AC-5, AC-6, AC-7, AC-9 (operators)
  - *Commit* `refactor(personal): close operator catalogs as entities`

### Group 3 — лист, резак, принтер, ламинатор

- *Depends on* Group 1 (не Group 2)

- [x] **3.1 Close Sheet** — step 3 (Sheet)
  - *Done when* `python -m pytest backend/test` зелёный; лист без имени, `rehydrate` без `mark_corrupt`, HTTP через `sheet_from_write_dto`
  - *Satisfies* AC-1, AC-2, AC-3, AC-4, AC-5, AC-6, AC-7, AC-9 (sheet)
  - *Commit* `refactor(sheet): close Sheet as entity with new and rehydrate`

- [ ] **3.2 Close Cutter** — step 3 (Cutter)
  - *Done when* `python -m pytest backend/test` зелёный; проверки стопы в `new`/`replace`/`rehydrate`, не в конструкторе
  - *Satisfies* AC-1, AC-2, AC-3, AC-4, AC-5, AC-6, AC-7, AC-8, AC-9 (cutter)
  - *Commit* `refactor(cutter): close Cutter as entity with new and rehydrate`

- [ ] **3.3 Close Printer** — step 3 (Printer)
  - *Done when* `python -m pytest backend/test` зелёный; `test_printer_rejects_blank_name` зовёт `new`/`replace`; `printer_from_dto` нет
  - *Satisfies* AC-1, AC-2, AC-3, AC-4, AC-5, AC-6, AC-7, AC-9 (printer)
  - *Commit* `refactor(printer): close Printer as entity with new and rehydrate`

- [ ] **3.4 Close Laminator** — step 3 (Laminator)
  - *Done when* `python -m pytest backend/test` зелёный; `kind` на replace можно сменить
  - *Satisfies* AC-1, AC-2, AC-3, AC-4, AC-5, AC-6, AC-7, AC-9 (laminator)
  - *Commit* `refactor(laminator): close Laminator as entity with new and rehydrate`

### Group 4 — плёнка: подклассы и запрет смены типа

- *Depends on* Group 1

- [ ] **4.1 Close film subclasses and lock kind** — step 4
  - *Done when* `python -m pytest backend/test` зелёный; `FilmDensity` на create/replace; PUT с другим `kind` → `InvalidInput`; пакет без формата в `rehydrate` → corrupt, не исключение
  - *Satisfies* AC-1, AC-2, AC-3, AC-4, AC-5, AC-6, AC-7, AC-8, AC-9 (film)
  - *Commit* `refactor(film): close film entities and reject kind change`

### Group 5 — пружина: тот же запрет смены типа

- *Depends on* Group 1, Group 4

- [ ] **5.1 Close spring subclasses and lock kind** — step 5
  - *Done when* `python -m pytest backend/test` зелёный; replace с другим `kind` → `InvalidInput`; полоска без длины в `rehydrate` → corrupt
  - *Satisfies* AC-1, AC-2, AC-3, AC-4, AC-5, AC-6, AC-7, AC-8, AC-9 (spring)
  - *Commit* `refactor(spring): close spring entities and reject kind change`

### Group 6 — добить `create` и HTTP-фейки

- *Depends on* Groups 1–5

- [ ] **6.1 Finish factory.new and replace HTTP leftovers** — step 6
  - *Done when* `python -m pytest backend/test` зелёный; в скоупе нет `factory.create`, `*_replace_from_dto`, конструктора каталожной сущности на HTTP replace
  - *Satisfies* AC-3, AC-9
  - *Commit* `refactor(catalog): finish factory.new and replace HTTP fakes`
