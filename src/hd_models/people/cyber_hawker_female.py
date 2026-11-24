"""HD Street Vendor — Cyber Hawker (Female): black-market shard & optic peddler."""

from hd_models.people.base_body import (
    FACE,
    FRONT,
     assemble,
    build_body,
    paint_eyes,
)
from hd_models.people.cyber_hawker import OUTFIT, detail_limbs, detail_torso
from hd_models.people.female_body import earrings, feminize, makeup, ponytail
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec


def detail_head(g: VoxelGrid) -> None:
    ponytail(g, "hair_black", hem_z=44, tie="neon_cyan")
    paint_eyes(g, "eye_dark")
    makeup(g, lips="seat_red", shadow="neon_cyan_off")
    earrings(g, "led_amber")
    # Jeweler's cyber-loupe over right eye (-X), sized to slimmed female skull
    g.fill_box((-6, FACE - 2, 53), (-2, FACE, 57), "chrome_dark")
    g.recolor_box((-5, FACE - 2, 54), (-3, FACE - 2, 56), "neon_cyan")


def build() -> list[ModelSpec]:
    grids = build_body(OUTFIT)
    detail_head(grids["head"])
    detail_torso(grids["torso"])
    detail_limbs(grids)
    feminize(grids, OUTFIT)
    # Repaint open jacket front & shard accents across the bust and hip steps
    torso = grids["torso"]
    torso.recolor_box((-2, FRONT - 2, 37), (1, FRONT - 1, 41), "rack_black")
    torso.set((-4, FRONT - 2, 39), "neon_cyan")
    torso.set((3, FRONT - 2, 39), "neon_magenta")
    torso.recolor_box((-2, FRONT - 1, 24), (1, FRONT - 1, 25), "chrome")
    return [assemble("cyber_hawker_female", grids)]
