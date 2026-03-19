from __future__ import annotations

from mini_arcade_core.scenes.systems.builtins import (
    GridBounds,
    GridCoord,
    GridLayout,
)

from .models import PlayWorld


def build_play_world(*, viewport: tuple[float, float]) -> PlayWorld:
    vw, vh = viewport
    bounds = GridBounds(cols=24, rows=16)
    layout = GridLayout(
        bounds=bounds,
        cell_width=28.0,
        cell_height=28.0,
        origin_x=(vw - (bounds.cols * 28.0)) * 0.5,
        origin_y=(vh - (bounds.rows * 28.0)) * 0.5 + 12.0,
    )
    start_row = bounds.rows // 2
    start_col = bounds.cols // 2
    return PlayWorld(
        entities=[],
        viewport=viewport,
        layout=layout,
        snake_cells=[
            GridCoord(col=start_col, row=start_row),
            GridCoord(col=start_col - 1, row=start_row),
            GridCoord(col=start_col - 2, row=start_row),
            GridCoord(col=start_col - 3, row=start_row),
        ],
        move_dir=GridCoord(col=1, row=0),
        queued_dir=GridCoord(col=1, row=0),
    )
