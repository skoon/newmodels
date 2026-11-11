"""Speedster: crimson friction-proof suit, gold ear wings, and glowing lightning crest."""

from themes.superhero.templates.base_character import (
    BACK,
    FACE,
    FRONT,
    Outfit,
    assemble,
    build_body,
)
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

OUTFIT = Outfit(
    skin="skin_hero",
    head_top="spandex_red",
    collar="spandex_red",
    torso="spandex_red",
    belt="belt_utility",
    legs="spandex_red",
    boots="belt_utility",
    upper_arm_R="spandex_red",
    lower_arm_R="spandex_red",
    hand_R="belt_utility",
    upper_arm_L="spandex_red",
    lower_arm_L="spandex_red",
    hand_L="belt_utility",
)


def _detail_head(g: VoxelGrid) -> None:
    # Crimson cowl covering head, exposing chin
    g.recolor_box((-4, FACE, 26), (3, 2, 30), "spandex_red")
    g.recolor_box((-4, 0, 24), (-4, 2, 30), "spandex_red")
    g.recolor_box((3, 0, 24), (3, 2, 30), "spandex_red")
    # Eyes
    g.recolor_box((-3, FACE, 27), (-2, FACE, 27), "eye_dark")
    g.recolor_box((1, FACE, 27), (2, FACE, 27), "eye_dark")
    # Gold ear wings on head sides (z=28..29)
    g.set((-4, 0, 28), "belt_utility")
    g.set((-4, 0, 29), "belt_utility")
    g.set((3, 0, 28), "belt_utility")
    g.set((3, 0, 29), "belt_utility")


def _detail_torso(g: VoxelGrid) -> None:
    # White circular emblem backing
    g.recolor_box((-2, FRONT, 18), (1, FRONT, 21), "spandex_white")
    # Glowing gold lightning bolt across chest
    g.recolor_box((-1, FRONT, 18), (0, FRONT, 21), "chest_emblem_glow")
    # Zig-zag gold lightning belt
    g.recolor_box((-4, FRONT, 12), (3, FRONT, 12), "belt_utility")
    g.recolor_box((-2, FRONT, 11), (1, FRONT, 11), "belt_utility")


def _detail_limbs(grids: dict[str, VoxelGrid]) -> None:
    # Lightning cuffs on forearms
    grids["lower_arm_R"].recolor_box((-7, FRONT, 13), (-5, BACK, 13), "belt_utility")
    grids["lower_arm_L"].recolor_box((4, FRONT, 13), (6, BACK, 13), "belt_utility")
    # Gold boot tops
    for side, x0 in (("R", -4), ("L", 1)):
        grids[f"lower_leg_{side}"].recolor_box((x0, FRONT, 3), (x0 + 2, BACK, 3), "belt_utility")


def build() -> list[ModelSpec]:
    grids = build_body(OUTFIT)
    _detail_head(grids["head"])
    _detail_torso(grids["torso"])
    _detail_limbs(grids)
    return [assemble("speedster", grids)]
