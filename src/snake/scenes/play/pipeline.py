from __future__ import annotations

from mini_arcade_core.scenes.systems.builtins import (
    FIRE_PARTICLE_PROFILE,
    ProceduralParticleBundle,
    particle_binding_with_profile,
)

from .systems import PlayRenderSystem, PlayRulesSystem


def build_play_systems() -> tuple[object, ...]:
    return (
        PlayRulesSystem(),
        PlayRenderSystem(),
        ProceduralParticleBundle(
            bindings=(
                particle_binding_with_profile(
                    profile=FIRE_PARTICLE_PROFILE,
                    state_getter=lambda ctx: ctx.world.eat_particles,
                    origin_getter=lambda ctx: ctx.world.eat_origin,
                    enabled_when=lambda ctx: ctx.world.eat_burst_timer > 0.0,
                    intensity_getter=lambda ctx: 0.45
                    + (
                        (ctx.world.eat_burst_timer / 0.12) * 0.8
                        if ctx.world.eat_burst_timer > 0.0
                        else 0.0
                    ),
                    viewport_getter=lambda ctx: ctx.world.viewport,
                    seed=17,
                ),
            ),
            render_order=106,
        ),
    )
