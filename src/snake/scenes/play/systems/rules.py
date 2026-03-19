from __future__ import annotations

from dataclasses import dataclass, field

from mini_arcade_core.engine.commands import ChangeSceneCommand
from mini_arcade_core.engine.entities import BaseEntity
from mini_arcade_core.scenes.systems.base_system import BaseSystem
from mini_arcade_core.scenes.systems.builtins import (
    CadenceBinding,
    CadenceSystem,
    GridCellSpawnBinding,
    GridCellSpawnSystem,
    GridCoord,
    occupied_grid_cells,
)
from mini_arcade_core.scenes.systems.phases import SystemPhase

from ..models import PlayTickContext

EAT_FLASH_DURATION = 0.22
SHAKE_DURATION = 0.16
EAT_BURST_DURATION = 0.12


def _is_reverse(current: GridCoord, desired: GridCoord) -> bool:
    return int(current.col) == -int(desired.col) and int(current.row) == -int(
        desired.row
    )


def _intent_direction(ctx: PlayTickContext) -> GridCoord | None:
    intent = ctx.intent
    if intent is None:
        return None
    if intent.move_up:
        return GridCoord(col=0, row=-1)
    if intent.move_down:
        return GridCoord(col=0, row=1)
    if intent.move_left:
        return GridCoord(col=-1, row=0)
    if intent.move_right:
        return GridCoord(col=1, row=0)
    return None


def _occupied_food_cells(ctx: PlayTickContext) -> set[GridCoord]:
    return set(ctx.world.snake_cells) | occupied_grid_cells(
        ctx.world.entities,
        coord_getter=lambda entity: getattr(entity, "grid_coord", None),
    )


def _choose_random_free_cell(
    ctx: PlayTickContext,
    cells: tuple[GridCoord, ...],
) -> GridCoord | None:
    if not cells:
        return None
    return ctx.world.rng.choice(cells)


def _spawn_food(ctx: PlayTickContext, cell: GridCoord) -> BaseEntity:
    world = ctx.world
    center_x, center_y = world.layout.cell_center(cell)
    size = max(
        12.0, min(world.layout.cell_width, world.layout.cell_height) - 10.0
    )
    entity = BaseEntity.from_dict(
        {
            "id": 1000
            + ctx.world.move_cadence.tick_count
            + len(world.entities)
            + 1,
            "name": "Food",
            "codename": "snake_food",
            "tags": ["food"],
            "transform": {
                "center": {"x": center_x, "y": center_y},
                "size": {"width": size, "height": size},
            },
            "shape": {"kind": "rect"},
            "style": {"fill": {"color": [255, 96, 96, 255]}},
        }
    )
    entity.grid_coord = cell
    return entity


def _step_feedback(ctx: PlayTickContext) -> None:
    world = ctx.world
    world.eat_flash_timer = max(0.0, world.eat_flash_timer - ctx.dt)
    world.shake_timer = max(0.0, world.shake_timer - ctx.dt)
    world.eat_burst_timer = max(0.0, world.eat_burst_timer - ctx.dt)


def _advance_snake(ctx: PlayTickContext) -> None:
    world = ctx.world
    if not world.alive or world.won:
        return

    world.move_dir = world.queued_dir
    head = world.snake_cells[0]
    next_head = head.translated(
        dcol=world.move_dir.col,
        drow=world.move_dir.row,
    )

    if not world.layout.contains(next_head):
        world.alive = False
        world.death_reason = "Hit the wall"
        return

    body_to_check = world.snake_cells[:-1]
    if next_head in body_to_check:
        world.alive = False
        world.death_reason = "Ran into yourself"
        return

    ate_food = world.food_cell() == next_head
    world.snake_cells = [next_head, *world.snake_cells]

    if ate_food:
        world.score += 1
        world.best_score = max(world.best_score, world.score)
        world.eat_origin = world.layout.cell_center(next_head)
        world.eat_flash_timer = EAT_FLASH_DURATION
        world.shake_timer = SHAKE_DURATION
        world.eat_burst_timer = EAT_BURST_DURATION
        world.clear_food()
    else:
        world.snake_cells.pop()

    total_cells = world.layout.bounds.cols * world.layout.bounds.rows
    if len(world.snake_cells) >= total_cells:
        world.won = True
        world.alive = False
        world.death_reason = "Filled the whole board"


@dataclass
class PlayRulesSystem(BaseSystem[PlayTickContext]):
    name: str = "play_rules"
    phase: int = SystemPhase.SIMULATION
    order: int = 20
    _cadence: CadenceSystem[PlayTickContext] = field(init=False, repr=False)
    _food_spawn: GridCellSpawnSystem[PlayTickContext] = field(
        init=False,
        repr=False,
    )

    def __post_init__(self) -> None:
        self._cadence = CadenceSystem(
            bindings=(
                CadenceBinding(
                    state_getter=lambda ctx: ctx.world.move_cadence,
                    interval_seconds=0.14,
                    on_tick=_advance_snake,
                    enabled_when=lambda ctx: ctx.world.alive
                    and not ctx.world.won,
                ),
            )
        )
        self._food_spawn = GridCellSpawnSystem(
            bindings=(
                GridCellSpawnBinding(
                    should_spawn=lambda ctx: ctx.world.food() is None
                    and ctx.world.alive
                    and not ctx.world.won,
                    bounds_getter=lambda ctx: ctx.world.layout.bounds,
                    occupied_cells_getter=_occupied_food_cells,
                    choose_cell=_choose_random_free_cell,
                    spawn=_spawn_food,
                ),
            )
        )

    def step(self, ctx: PlayTickContext):
        _step_feedback(ctx)

        desired = _intent_direction(ctx)
        if desired is not None and not _is_reverse(
            ctx.world.move_dir, desired
        ):
            ctx.world.queued_dir = desired

        if (
            ctx.intent is not None
            and ctx.intent.restart
            and (not ctx.world.alive or ctx.world.won)
        ):
            ctx.commands.push(ChangeSceneCommand("play"))
            return

        self._cadence.step(ctx)
        self._food_spawn.step(ctx)
