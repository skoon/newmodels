"""Knight: heavy plate armor, horned iron helm, gold lion heraldry, and chainmail."""

from themes.fantasy.templates.base_character import (
    BACK,
    FACE,
    FRONT,
    Outfit,
    add_pauldrons,
    assemble,
    build_body,
)
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

OUTFIT = Outfit(
    skin="skin_fair",
    head_top="forged_iron",
    collar="forged_iron",
    torso="royal_blue",
    belt="leather_dark",
    legs="forged_iron",
    boots="aged_iron",
    upper_arm_R="forged_iron",
    lower_arm_R="forged_iron",
    hand_R="aged_iron",
    upper_arm_L="forged_iron",
    lower_arm_L="forged_iron",
    hand_L="aged_iron",
)


def _detail_head(g: VoxelGrid) -> None:
    # Full plate helmet with horizontal visor slit
    g.recolor_box((-4, FACE, 24), (3, 2, 30), "forged_iron")
    # Visor slit across the eyes
    g.recolor_box((-3, FACE, 27), (2, FACE, 27), "aged_iron")
    g.recolor_box((-2, FACE, 27), (-1, FACE, 27), "eye_dark")
    g.recolor_box((0, FACE, 27), (1, FACE, 27), "eye_dark")
    # Gold decorative crest
    g.recolor_box((-1, FACE, 29), (0, 1, 31), "gold_coin")


def _detail_torso(g: VoxelGrid) -> None:
    # Gold heraldic cross/emblem on chest
    g.recolor_box((-1, FRONT, 15), (0, FRONT, 20), "gold_coin")
    g.recolor_box((-3, FRONT, 17), (2, FRONT, 18), "gold_coin")
    # Gold belt buckle
    g.recolor_box((-1, FRONT, 12), (0, FRONT, 12), "gold_coin")
    # Iron backplate
    g.recolor_box((-4, BACK, 13), (3, BACK, 22), "forged_iron")


def _detail_limbs(grids: dict[str, VoxelGrid]) -> None:
    add_pauldrons(grids, "forged_iron", "gold_coin")
    for side, x0 in (("R", -4), ("L", 1)):
        # Steel poleyn/knee cops
        grids[f"upper_leg_{side}"].recolor_box((x0, FRONT, 5), (x0 + 2, FRONT, 5), "steel_blade")
        grids[f"lower_leg_{side}"].recolor_box((x0, FRONT, 4), (x0 + 2, FRONT, 4), "steel_blade")


def build() -> list[ModelSpec]:
    grids = build_body(OUTFIT)
    _detail_head(grids["head"])
    _detail_torso(grids["torso"])
    _detail_limbs(grids)
    return [assemble("knight", grids)]
