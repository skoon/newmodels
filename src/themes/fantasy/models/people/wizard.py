"""Wizard: flowing arcane robes, long white-grey beard, wizard hat, and glowing rune pouch."""

from themes.fantasy.templates.base_character import (
    BACK,
    FACE,
    FRONT,
    Outfit,
    add_robe_hem,
    add_wizard_hat,
    assemble,
    build_body,
)
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

OUTFIT = Outfit(
    skin="skin_fair",
    head_top="arcane_purple",
    collar="cloth_linen",
    torso="arcane_purple",
    belt="leather_brown",
    legs="arcane_purple",
    boots="leather_dark",
    upper_arm_R="arcane_purple",
    lower_arm_R="cloth_linen",
    hand_R="skin_fair",
    upper_arm_L="arcane_purple",
    lower_arm_L="cloth_linen",
    hand_L="skin_fair",
)


def _detail_head(g: VoxelGrid) -> None:
    # Eyes
    g.recolor_box((-3, FACE, 27), (-2, FACE, 27), "eye_dark")
    g.recolor_box((1, FACE, 27), (2, FACE, 27), "eye_dark")
    # Long flowing grey beard from chin down
    g.recolor_box((-3, FACE, 24), (2, FACE, 25), "hair_grey")
    g.recolor_box((-2, FACE, 22), (1, FACE, 23), "hair_grey")
    # Wizard hat
    add_wizard_hat(g, "arcane_purple", "gold_coin")


def _detail_torso(g: VoxelGrid) -> None:
    # Gold decorative trim along robe front
    g.recolor_box((-1, FRONT, 13), (0, FRONT, 22), "gold_coin")
    # Belt buckle
    g.recolor_box((-1, FRONT, 12), (0, FRONT, 12), "gold_coin")
    # Glowing arcane rune pouch on the hip (only 2 emissive voxels, well under 5%)
    g.recolor_box((2, FRONT, 12), (3, FRONT, 12), "rune_glow_cyan")


def _detail_limbs(grids: dict[str, VoxelGrid]) -> None:
    add_robe_hem(grids, "arcane_purple")
    # Gold trim on cuffs
    grids["lower_arm_R"].recolor_box((-7, FRONT, 13), (-5, BACK, 13), "gold_coin")
    grids["lower_arm_L"].recolor_box((4, FRONT, 13), (6, BACK, 13), "gold_coin")


def build() -> list[ModelSpec]:
    grids = build_body(OUTFIT)
    _detail_head(grids["head"])
    _detail_torso(grids["torso"])
    _detail_limbs(grids)
    return [assemble("wizard", grids)]
