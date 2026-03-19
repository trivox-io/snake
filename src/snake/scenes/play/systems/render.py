from __future__ import annotations

from dataclasses import dataclass

from mini_arcade_core.engine.render.packet import RenderPacket
from mini_arcade_core.scenes.systems.base_system import BaseSystem
from mini_arcade_core.scenes.systems.phases import SystemPhase

from ..models import PlayTickContext

EAT_FLASH_DURATION = 0.22
SHAKE_DURATION = 0.16


def _mix_channel(base: int, peak: int, amount: float) -> int:
    return int(round(base + ((peak - base) * amount)))


def _mix_color(
    base: tuple[int, int, int],
    peak: tuple[int, int, int],
    amount: float,
) -> tuple[int, int, int]:
    return tuple(_mix_channel(b, p, amount) for b, p in zip(base, peak))


@dataclass
class PlayRenderSystem(BaseSystem[PlayTickContext]):
    name: str = "play_render"
    phase: int = SystemPhase.RENDERING
    order: int = 100

    def step(self, ctx: PlayTickContext):
        world = ctx.world
        vw, vh = world.viewport
        layout = world.layout
        food_cell = world.food_cell()
        flash = min(
            1.0,
            world.eat_flash_timer / EAT_FLASH_DURATION,
        )
        shake = min(
            1.0,
            world.shake_timer / SHAKE_DURATION,
        )
        shake_px = 7.0 * shake
        offset_x = (
            world.rng.uniform(-shake_px, shake_px) if shake > 0.0 else 0.0
        )
        offset_y = (
            world.rng.uniform(-shake_px, shake_px) if shake > 0.0 else 0.0
        )
        background_color = _mix_color(
            (9, 13, 18),
            (44, 26, 20),
            flash,
        )
        board_color = _mix_color(
            (20, 30, 24),
            (40, 30, 22),
            flash * 0.85,
        )
        grid_color = _mix_color(
            (30, 46, 36),
            (82, 56, 38),
            flash * 0.75,
        )

        def draw(backend):
            backend.render.draw_rect(
                0,
                0,
                int(vw),
                int(vh),
                color=background_color,
            )

            board_x = int(layout.origin_x + offset_x) - 10
            board_y = int(layout.origin_y + offset_y) - 10
            board_w = int(layout.bounds.cols * layout.cell_width) + 20
            board_h = int(layout.bounds.rows * layout.cell_height) + 20
            backend.render.draw_rect(
                board_x,
                board_y,
                board_w,
                board_h,
                color=board_color,
            )

            for row in range(layout.bounds.rows + 1):
                y = int(
                    layout.origin_y + offset_y + (row * layout.cell_height)
                )
                backend.render.draw_line(
                    int(layout.origin_x + offset_x),
                    y,
                    int(
                        layout.origin_x
                        + offset_x
                        + (layout.bounds.cols * layout.cell_width)
                    ),
                    y,
                    color=grid_color,
                )
            for col in range(layout.bounds.cols + 1):
                x = int(layout.origin_x + offset_x + (col * layout.cell_width))
                backend.render.draw_line(
                    x,
                    int(layout.origin_y + offset_y),
                    x,
                    int(
                        layout.origin_y
                        + offset_y
                        + (layout.bounds.rows * layout.cell_height)
                    ),
                    color=grid_color,
                )

            if food_cell is not None:
                food_x, food_y, food_w, food_h = layout.cell_rect(food_cell)
                backend.render.draw_rect(
                    int(food_x + offset_x) + 6,
                    int(food_y + offset_y) + 6,
                    int(food_w) - 12,
                    int(food_h) - 12,
                    color=_mix_color(
                        (255, 96, 96), (255, 178, 118), flash * 0.45
                    ),
                )

            for index, cell in enumerate(world.snake_cells):
                cell_x, cell_y, cell_w, cell_h = layout.cell_rect(cell)
                inset = 4
                color = (110, 255, 140) if index == 0 else (52, 190, 96)
                if index == 0 and flash > 0.0:
                    color = _mix_color(color, (196, 255, 180), flash * 0.55)
                backend.render.draw_rect(
                    int(cell_x + offset_x) + inset,
                    int(cell_y + offset_y) + inset,
                    int(cell_w) - (inset * 2),
                    int(cell_h) - (inset * 2),
                    color=color,
                )

            backend.text.draw(
                20 + int(round(offset_x * 0.45)),
                18 + int(round(offset_y * 0.45)),
                f"Score: {world.score}   Length: {len(world.snake_cells)}",
                color=(232, 242, 236),
                font_size=20,
            )
            backend.text.draw(
                20 + int(round(offset_x * 0.45)),
                44 + int(round(offset_y * 0.45)),
                "Move: arrows / WASD   Restart: Enter or Space after game over   Pause: Esc",
                color=(188, 204, 194),
                font_size=16,
            )

            if not world.alive:
                overlay_w = 420
                overlay_h = 120
                overlay_x = int((vw - overlay_w) * 0.5 + offset_x * 0.35)
                overlay_y = int((vh - overlay_h) * 0.5 + offset_y * 0.35) - 12
                backend.render.draw_rect(
                    overlay_x,
                    overlay_y,
                    overlay_w,
                    overlay_h,
                    color=(0, 0, 0, 210),
                )
                headline = "You Win!" if world.won else "Game Over"
                backend.text.draw(
                    overlay_x + 124,
                    overlay_y + 24,
                    headline,
                    color=(255, 255, 255),
                    font_size=28,
                )
                backend.text.draw(
                    overlay_x + 58,
                    overlay_y + 58,
                    world.death_reason or "Press Enter or Space to restart",
                    color=(220, 220, 220),
                    font_size=18,
                )
                backend.text.draw(
                    overlay_x + 80,
                    overlay_y + 84,
                    "Press Enter or Space to restart",
                    color=(160, 210, 170),
                    font_size=18,
                )

        ctx.packet = RenderPacket.from_ops([draw])
