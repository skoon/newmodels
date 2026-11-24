"""HD Street Vendor — Synth Bartender (Female): neon drink & noodle stall vendor."""

from hd_models.people.base_body import (
    FACE,
    FRONT,
    assemble,
    build_body,
    paint_eyes,
)
from hd_models.people.female_body import earrings, feminize, long_hair, makeup
from hd_models.people.synth_bartender import OUTFIT, detail_limbs, detail_torso
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec


def detail_head(g: VoxelGrid) -> None:
    long_hair(g, "hair_black", hem_z=38, streak_key="neon_magenta")
    paint_eyes(g, "eye_dark")
    makeup(g, lips="seat_red", shadow="led_amber_off")
    earrings(g, "neon_cyan")
    # Glowing translucent sun visor across brow
    g.fill_box((-6, FACE - 2, 58), (5, FACE - 1, 59), "neon_magenta")


def build() -> list[ModelSpec]:
    grids = build_body(OUTFIT)
    detail_head(grids["head"])
    detail_torso(grids["torso"])
    detail_limbs(grids)
    feminize(grids, OUTFIT)
    # Repaint apron & stains across the bust and hip steps
    torso = grids["torso"]
    torso.recolor_box((-5, FRONT - 2, 37), (4, FRONT - 1, 40), "apron_cream")
    torso.recolor_box((-6, FRONT - 1, 22), (5, FRONT - 1, 25), "apron_cream")
    torso.set((-2, FRONT - 2, 38), "apron_stain")
    torso.set((2, FRONT - 1, 24), "apron_stain")
    return [assemble("synth_bartender_female", grids)]
