"""Rogue: leather armor, crimson assassin cowl, shadowed face, and dagger sheaths."""

from themes.fantasy.templates.base_character import (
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
    skin="skin_fair",
    head_top="hood_crimson",
    collar="hood_crimson",
    torso="leather_dark",
    belt="leather_brown",
    legs="cloth_dark",
    boots="leather_dark",
    upper_arm_R="leather_dark",
    lower_arm_R="leather_brown",
    hand_R="leather_dark",
    upper_arm_L="leather_dark",
    lower_arm_L="leather_brown",
    hand_L="leather_dark",
)


def _detail_head(g: VoxelGrid) -> None:
    # Crimson hood framing head sides and back
    g.recolor_box((-4, 0, 24), (-4, 2, 30), "hood_crimson")
    g.recolor_box((3, 0, 24), (3, 2, 30), "hood_crimson")
    g.recolor_box((-4, 1, 24), (3, 2, 30), "hood_crimson")
    # Face mask covering nose/mouth
    g.recolor_box((-4, FACE, 24), (3, FACE, 26), "cloth_dark")
    # Piercing eyes
    g.recolor_box((-3, FACE, 27), (-2, FACE, 27), "eye_dark")
    g.recolor_box((1, FACE, 27), (2, FACE, 27), "eye_dark")
    # Shadowed brow under hood
    g.recolor_box((-4, FACE, 29), (3, FACE, 30), "hood_crimson")


def _detail_torso(g: VoxelGrid) -> None:
    # Studded leather vest
    g.recolor_box((-3, FRONT, 15), (-3, FRONT, 21), "forged_iron")
    g.recolor_box((2, FRONT, 15), (2, FRONT, 21), "forged_iron")
    # Leather harness across chest
    g.recolor_box((-2, FRONT, 16), (1, FRONT, 19), "leather_brown")
    # Belt buckle and pouch
    g.recolor_box((-1, FRONT, 12), (0, FRONT, 12), "aged_brass")
    g.recolor_box((2, FRONT, 11), (3, FRONT, 12), "leather_brown")


def _detail_limbs(grids: dict[str, VoxelGrid]) -> None:
    # Leather bracers on forearms
    grids["lower_arm_R"].recolor_box((-7, FRONT, 14), (-5, BACK, 16), "leather_brown")
    grids["lower_arm_L"].recolor_box((4, FRONT, 14), (6, BACK, 16), "leather_brown")
    # Brass studs on bracers
    grids["lower_arm_R"].recolor_box((-7, FRONT, 15), (-7, FRONT, 15), "aged_brass")
    grids["lower_arm_L"].recolor_box((6, FRONT, 15), (6, FRONT, 15), "aged_brass")


def build() -> list[ModelSpec]:
    grids = build_body(OUTFIT)
    _detail_head(grids["head"])
    _detail_torso(grids["torso"])
    _detail_limbs(grids)
    return [assemble("rogue", grids)]
