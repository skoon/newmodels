"""HD Business Person — Corp Director (Female): Zaibatsu board executive."""

from hd_models.people.base_body import (
    FACE,
    FRONT,
    Outfit,
    assemble,
    build_body,
    paint_eyes,
)
from hd_models.people.corp_director import detail_limbs, detail_torso
from hd_models.people.female_body import earrings, feminize, long_hair, makeup
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

FEMALE_OUTFIT = Outfit(
    skin="skin_pale",
    head_top="hair_black",
    collar="corp_white",
    torso="corp_navy",
    belt="helmet_black",
    legs="skin_pale",
    boots="helmet_black",
    upper_arm_R="corp_navy",
    lower_arm_R="corp_navy",
    hand_R="skin_pale",
    upper_arm_L="corp_navy",
    lower_arm_L="corp_navy",
    hand_L="skin_pale",
)


def detail_head(g: VoxelGrid) -> None:
    long_hair(g, "hair_black", hem_z=36)
    paint_eyes(g, "eye_dark")
    makeup(g, lips="seat_red", shadow="corp_plate")
    earrings(g, "led_amber")
    # Amber cyber-optic monocle on right eye (-X)
    g.recolor_box((-5, FACE, 54), (-3, FACE, 56), "led_amber")
    g.recolor_box((-5, FACE, 56), (-3, FACE, 56), "chrome")


def build() -> list[ModelSpec]:
    grids = build_body(FEMALE_OUTFIT)
    detail_head(grids["head"])
    detail_torso(grids["torso"])
    detail_limbs(grids)
    # Tailored pencil skirt on upper legs
    for side, x0 in (("R", -8), ("L", 2)):
        skirt = grids[f"upper_leg_{side}"]
        skirt.recolor_box((x0, FRONT, 11), (x0 + 5, 3, 21), "corp_navy")
        skirt.recolor_box((x0, FRONT, 11), (x0 + 5, 3, 12), "corp_plate")
    feminize(grids, FEMALE_OUTFIT)
    # Repaint crisp white blouse & glowing magenta tie across the bust step
    torso = grids["torso"]
    torso.recolor_box((-2, FRONT - 2, 38), (1, FRONT - 1, 41), "corp_white")
    torso.recolor_box((-1, FRONT - 2, 37), (0, FRONT - 2, 40), "neon_magenta")
    torso.recolor_box((-2, FRONT - 1, 24), (1, FRONT - 1, 25), "chrome")
    return [assemble("corp_director_female", grids)]
