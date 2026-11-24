"""HD Business Person — Corp Fixer (Female): street-level corporate dealmaker & broker."""

from hd_models.people.base_body import (
    FACE,
    FRONT,
    assemble,
    build_body,
    paint_eyes,
)
from hd_models.people.corp_fixer import OUTFIT, detail_limbs, detail_torso
from hd_models.people.female_body import earrings, feminize, makeup, ponytail
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec


def detail_head(g: VoxelGrid) -> None:
    ponytail(g, "hair_black", hem_z=42, tie="led_amber")
    paint_eyes(g, "eye_dark")
    makeup(g, lips="seat_red", shadow="corp_navy")
    earrings(g, "neon_cyan")
    # Frameless cyan AR glasses sized to slimmed female skull (x=-6..5)
    g.fill_box((-5, FACE - 1, 54), (-2, FACE - 1, 56), "neon_cyan")
    g.fill_box((1, FACE - 1, 54), (4, FACE - 1, 56), "neon_cyan")
    g.fill_box((-2, FACE - 1, 55), (1, FACE - 1, 55), "chrome")


def build() -> list[ModelSpec]:
    grids = build_body(OUTFIT)
    detail_head(grids["head"])
    detail_torso(grids["torso"])
    detail_limbs(grids)
    feminize(grids, OUTFIT)
    # Repaint inner dress shirt & amber clasp across the bust step
    torso = grids["torso"]
    torso.recolor_box((-2, FRONT - 2, 37), (1, FRONT - 1, 41), "rack_black")
    torso.recolor_box((-1, FRONT - 2, 37), (0, FRONT - 2, 40), "corp_white")
    torso.recolor_box((-1, FRONT - 2, 39), (0, FRONT - 2, 40), "led_amber")
    torso.recolor_box((-2, FRONT - 1, 24), (1, FRONT - 1, 25), "chrome")
    return [assemble("corp_fixer_female", grids)]
