"""Astronaut: bulky white EVA pressure suit, reflective gold solar visor, and chest life-support unit."""

from themes.scifi.templates.base_character import (
    BACK,
    FACE,
    FRONT,
    Outfit,
    add_eva_pack,
    add_helmet_visor,
    assemble,
    build_body,
)
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

OUTFIT = Outfit(
    skin="skin_space",
    head_top="hull_white",
    collar="seal_rubber",
    torso="hull_white",
    belt="seal_rubber",
    legs="hull_white",
    boots="hull_dark",
    upper_arm_R="hull_white",
    lower_arm_R="hull_white",
    hand_R="hull_grey",
    upper_arm_L="hull_white",
    lower_arm_L="hull_white",
    hand_L="hull_grey",
)


def _detail_head(g: VoxelGrid) -> None:
    add_helmet_visor(g, "hull_white", "visor_gold")
    # Red mission commander helmet stripe on crown
    g.recolor_box((-1, FACE + 1, 31), (0, 1, 31), "hazard_orange")


def _detail_torso(g: VoxelGrid) -> None:
    # Chest life-support module with status indicators
    g.recolor_box((-3, FRONT, 17), (2, FRONT, 21), "hull_grey")
    g.recolor_box((-2, FRONT, 18), (1, FRONT, 20), "carbon_black")
    # Life support indicator (subtle 2 emissive voxels)
    g.recolor_box((-1, FRONT, 19), (0, FRONT, 19), "terminal_green")
    # Mission flag patch
    g.recolor_box((-3, FRONT, 22), (-2, FRONT, 22), "hazard_orange")
    # Life support backpack
    add_eva_pack(g, "hull_white", "hull_dark")


def _detail_limbs(grids: dict[str, VoxelGrid]) -> None:
    # Mission arm patches and pressure seals
    grids["upper_arm_R"].recolor_box((-7, FRONT, 19), (-5, FRONT, 19), "hazard_orange")
    grids["upper_arm_L"].recolor_box((4, FRONT, 19), (6, FRONT, 19), "suit_navy")
    # Joint pressure seals at knees
    for side, x0 in (("R", -4), ("L", 1)):
        grids[f"upper_leg_{side}"].recolor_box((x0, FRONT, 5), (x0 + 2, BACK, 5), "seal_rubber")
        grids[f"lower_leg_{side}"].recolor_box((x0, FRONT, 4), (x0 + 2, BACK, 4), "seal_rubber")


def build() -> list[ModelSpec]:
    grids = build_body(OUTFIT)
    _detail_head(grids["head"])
    _detail_torso(grids["torso"])
    _detail_limbs(grids)
    return [assemble("astronaut", grids)]
