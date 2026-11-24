"""HD Hacker — Deep Diver (Female): full-immersion cyberspace icebreaker netrunner."""

from hd_models.people.base_body import (
    FACE,
    FRONT,
    HEAD_BACK,
    assemble,
    build_body,
)
from hd_models.people.deep_diver import OUTFIT, detail_limbs, detail_torso
from hd_models.people.female_body import asymmetric_bob, feminize, makeup
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec


def detail_head(g: VoxelGrid) -> None:
    asymmetric_bob(g, "hair_black", accent_key="neon_cyan")
    makeup(g, lips="neon_magenta_off")
    # Wrap-around VR neural visor sized to slimmed female skull (x=-6..5)
    g.fill_box((-6, FACE - 1, 54), (5, FACE, 57), "bezel")
    g.recolor_box((-5, FACE - 1, 55), (4, FACE - 1, 56), "neon_cyan")
    g.recolor_box((-1, FACE - 1, 55), (0, FACE - 1, 56), "neon_magenta")
    g.recolor_box((-6, 1, 54), (5, HEAD_BACK, 57), "helmet_black")


def build() -> list[ModelSpec]:
    grids = build_body(OUTFIT)
    detail_head(grids["head"])
    detail_torso(grids["torso"])
    detail_limbs(grids)
    feminize(grids, OUTFIT)
    # Repaint glowing coolant channel across the sculpted bust and hip steps
    torso = grids["torso"]
    torso.recolor_box((-4, FRONT - 2, 37), (3, FRONT - 1, 41), "hoodie_dark")
    torso.recolor_box((-1, FRONT - 2, 37), (0, FRONT - 1, 41), "neon_cyan")
    torso.recolor_box((-1, FRONT - 2, 39), (0, FRONT - 2, 39), "neon_magenta")
    torso.recolor_box((-2, FRONT - 1, 24), (1, FRONT - 1, 25), "deck_grey")
    return [assemble("deep_diver_female", grids)]
