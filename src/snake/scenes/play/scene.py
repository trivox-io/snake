from __future__ import annotations

from snake.scenes.commands import PauseGameCommand
from snake.scenes.play.bootstrap import build_play_world
from snake.scenes.play.models import PlayIntent, PlayTickContext, PlayWorld
from snake.scenes.play.pipeline import build_play_systems

from mini_arcade_core.scenes.autoreg import register_scene
from mini_arcade_core.scenes.bootstrap import scene_viewport
from mini_arcade_core.scenes.game_scene import (
    GameScene,
    GameSceneSystemsConfig,
)


def _build_play_intent(actions, _ctx: PlayTickContext) -> PlayIntent:
    return PlayIntent(
        move_up=actions.down("move_up"),
        move_down=actions.down("move_down"),
        move_left=actions.down("move_left"),
        move_right=actions.down("move_right"),
        restart=actions.pressed("restart"),
        pause=actions.pressed("pause"),
    )


@register_scene("play")
class PlayScene(GameScene[PlayTickContext, PlayWorld]):
    tick_context_type = PlayTickContext
    systems_config = GameSceneSystemsConfig(
        controls_scene_key="play",
        intent_factory=_build_play_intent,
        input_fallback_bindings={
            "move_up": {
                "type": "digital",
                "keys": ["UP", "W"],
            },
            "move_down": {
                "type": "digital",
                "keys": ["DOWN", "S"],
            },
            "move_left": {
                "type": "digital",
                "keys": ["LEFT", "A"],
            },
            "move_right": {
                "type": "digital",
                "keys": ["RIGHT", "D"],
            },
            "restart": {
                "type": "digital",
                "keys": ["ENTER", "SPACE"],
            },
            "pause": {
                "type": "digital",
                "keys": ["ESCAPE"],
            },
        },
        pause_command_factory=lambda _ctx: PauseGameCommand(),
    )

    def on_enter(self):
        self.world = build_play_world(viewport=scene_viewport(self))
        self.systems.extend(build_play_systems())

    def debug_overlay_lines(self) -> list[str]:
        return [
            f"score: {self.world.score}",
            f"length: {len(self.world.snake_cells)}",
            f"alive: {self.world.alive}",
            f"won: {self.world.won}",
            (
                "head: "
                f"({self.world.snake_cells[0].col},"
                f" {self.world.snake_cells[0].row})"
            ),
            (
                "dir: "
                f"({self.world.move_dir.col},"
                f" {self.world.move_dir.row})"
            ),
            f"cadence_ticks: {self.world.move_cadence.tick_count}",
        ]
