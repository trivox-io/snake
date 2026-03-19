from __future__ import annotations

import random
from dataclasses import dataclass, field

from mini_arcade_core.engine.entities import BaseEntity
from mini_arcade_core.scenes.sim_scene import (
    BaseIntent,
    BaseTickContext,
    BaseWorld,
)
from mini_arcade_core.scenes.systems.builtins import (
    CadenceState,
    GridCoord,
    GridLayout,
    ProceduralParticleEmitterState,
)


@dataclass
class PlayWorld(BaseWorld):
    viewport: tuple[float, float]
    layout: GridLayout
    snake_cells: list[GridCoord]
    move_dir: GridCoord
    queued_dir: GridCoord
    move_cadence: CadenceState = field(default_factory=CadenceState)
    score: int = 0
    best_score: int = 0
    alive: bool = True
    won: bool = False
    death_reason: str = ""
    eat_flash_timer: float = 0.0
    shake_timer: float = 0.0
    eat_burst_timer: float = 0.0
    eat_origin: tuple[float, float] = (0.0, 0.0)
    eat_particles: ProceduralParticleEmitterState = field(
        default_factory=ProceduralParticleEmitterState
    )
    rng: random.Random = field(
        default_factory=lambda: random.Random(17),
        repr=False,
    )

    def food(self) -> BaseEntity | None:
        foods = self.get_entities_by_tag("food")
        return foods[0] if foods else None

    def food_cell(self) -> GridCoord | None:
        return getattr(self.food(), "grid_coord", None)

    def clear_food(self) -> None:
        food = self.food()
        if food is not None:
            self.remove_entities_by_ids([food.id])


@dataclass(frozen=True)
class PlayIntent(BaseIntent):
    move_up: bool = False
    move_down: bool = False
    move_left: bool = False
    move_right: bool = False
    restart: bool = False
    pause: bool = False


@dataclass
class PlayTickContext(BaseTickContext[PlayWorld, PlayIntent]):
    pass
