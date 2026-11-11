"""Street worker: neon crop jacket and hot pants, fishnets, long pink hair.

Kept to street-fashion cues - glowing hair tips, choker gem, garter lights -
rather than anything explicit, so the silhouette reads at game distance.
"""

from models.people.base_body import FACE, FRONT, Outfit, assemble, build_body
from models.people.female_body import earrings, feminize, long_hair, makeup
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

OUTFIT = Outfit(
    skin="skin_tan",
    head_top="graffiti_pink",
    collar="chrome",
    torso="graffiti_pink",
    belt="helmet_black",
    legs="skin_tan",
    boots="boot_black",
    upper_arm_R="graffiti_pink",
    lower_arm_R="jacket_dark",
    hand_R="skin_tan",
    upper_arm_L="graffiti_pink",
    lower_arm_L="jacket_dark",
    hand_L="skin_tan",
)


def detail_head(g: VoxelGrid) -> None:
    long_hair(g, "graffiti_pink", hem_z=17)
    # the ends of the hair are lit
    g.recolor_box((-2, 3, 17), (1, 3, 20), "neon_magenta")
    makeup(g, shadow="neon_magenta")
    earrings(g)
    g.recolor_box((-3, FACE, 27), (-2, FACE, 27), "eye_dark")
    g.recolor_box((1, FACE, 27), (2, FACE, 27), "eye_dark")


def detail_torso(g: VoxelGrid) -> None:
    # cropped top over a bare midriff
    g.recolor_box((-4, FRONT, 13), (3, 1, 17), "skin_tan")
    g.recolor_box((-4, FRONT, 18), (3, 1, 18), "seat_red")
    g.recolor_box((-1, FRONT, 23), (0, FRONT, 23), "neon_magenta")
    g.recolor_box((-1, FRONT, 12), (0, FRONT, 12), "chrome")


def detail_limbs(grids: dict[str, VoxelGrid]) -> None:
    for side, x0 in (("R", -4), ("L", 1)):
        upper = grids[f"upper_leg_{side}"]
        upper.recolor_box((x0, FRONT, 9), (x0 + 2, 1, 10), "helmet_black")
        upper.recolor_box((x0, FRONT, 5), (x0 + 2, 1, 8), "skin_tan")
        for z in (6, 8):
            upper.recolor_box((x0 + 1, FRONT, z), (x0 + 1, 1, z), "cable_black")
        boots = grids[f"lower_leg_{side}"]
        boots.recolor_box((x0, FRONT, 0), (x0 + 2, 1, 4), "boot_black")
        boots.recolor_box((x0, FRONT, 4), (x0 + 2, 1, 4), "chrome")
    grids["upper_leg_R"].set((-3, FRONT, 8), "led_green")
    grids["upper_leg_L"].set((2, FRONT, 8), "led_green")
    grids["lower_arm_L"].fill_box((4, FRONT - 1, 11), (5, FRONT - 1, 12), "tape_grey")


def build() -> list[ModelSpec]:
    grids = build_body(OUTFIT)
    detail_head(grids["head"])
    detail_torso(grids["torso"])
    detail_limbs(grids)
    feminize(grids, OUTFIT)
    grids["torso"].recolor_box((-2, FRONT - 1, 19), (1, FRONT - 1, 19), "seat_red")
    return [assemble("hooker", grids)]
