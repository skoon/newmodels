"""Combat android: lightweight white ceramic carapace over carbon endoskeleton with glowing cyan optical strip."""

from themes.scifi.templates.base_character import (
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
    skin="carbon_black",
    head_top="hull_white",
    collar="carbon_black",
    torso="hull_white",
    belt="carbon_black",
    legs="hull_white",
    boots="carbon_black",
    upper_arm_R="hull_white",
    lower_arm_R="carbon_black",
    hand_R="carbon_black",
    upper_arm_L="hull_white",
    lower_arm_L="carbon_black",
    hand_L="carbon_black",
)


def _detail_head(g: VoxelGrid) -> None:
    # Sleek white chassis over head
    g.recolor_box((-4, FACE, 28), (3, 2, 31), "hull_white")
    g.recolor_box((-4, 0, 24), (3, 2, 30), "carbon_black")
    # Glowing cyan optical visor slit
    g.recolor_box((-3, FACE, 27), (2, FACE, 27), "warp_plasma_cyan")
    # Chiseled jawline
    g.recolor_box((-3, FACE, 24), (2, FACE, 25), "hull_white")


def _detail_torso(g: VoxelGrid) -> None:
    # Carbon endoskeleton cutaways on sides
    g.recolor_box((-4, FRONT, 13), (-4, BACK, 16), "carbon_black")
    g.recolor_box((3, FRONT, 13), (3, BACK, 16), "carbon_black")
    # Central heat dissipation vent on spine
    g.recolor_box((-1, BACK, 14), (0, BACK, 21), "carbon_black")
    # Glowing power capacitor node on chest (2 emissive voxels)
    g.recolor_box((-1, FRONT, 18), (0, FRONT, 19), "warp_plasma_cyan")


def _detail_limbs(grids: dict[str, VoxelGrid]) -> None:
    # Joint pivot servos on elbows
    grids["upper_arm_R"].recolor_box((-7, FRONT, 17), (-5, BACK, 17), "carbon_black")
    grids["upper_arm_L"].recolor_box((4, FRONT, 17), (6, BACK, 17), "carbon_black")
    # Knee joint servos
    for side, x0 in (("R", -4), ("L", 1)):
        grids[f"upper_leg_{side}"].recolor_box((x0, FRONT, 5), (x0 + 2, BACK, 5), "carbon_black")
        grids[f"lower_leg_{side}"].recolor_box((x0, FRONT, 4), (x0 + 2, BACK, 4), "carbon_black")


def build() -> list[ModelSpec]:
    grids = build_body(OUTFIT)
    _detail_head(grids["head"])
    _detail_torso(grids["torso"])
    _detail_limbs(grids)
    return [assemble("combat_android", grids)]
