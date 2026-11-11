"""Noodle vendor: cap, stained apron over a bright shirt, rolled sleeves, wrist implant."""

from models.people.base_body import BACK, FACE, FRONT, Outfit, assemble, build_body
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

OUTFIT = Outfit(
    skin="skin_brown",
    head_top="cap_red",
    collar="apron_cream",
    torso="shirt_orange",
    belt="apron_stain",
    legs="pants_blue",
    boots="shoe_brown",
    upper_arm_R="shirt_orange",
    lower_arm_R="skin_brown",
    hand_R="skin_brown",
    upper_arm_L="shirt_orange",
    lower_arm_L="skin_brown",
    hand_L="skin_brown",
)

APRON_STAINS = ((-2, 15), (-1, 15), (1, 18), (0, 13), (2, 14))


def _detail_head(g: VoxelGrid) -> None:
    g.recolor_box((-4, FACE, 30), (3, 2, 30), "cap_red")
    g.fill_box((-3, FACE - 2, 30), (2, FACE - 1, 30), "cap_red")
    g.recolor_box((-4, 2, 26), (3, 2, 29), "hair_black")
    g.recolor_box((-4, 0, 27), (-4, 2, 29), "hair_black")
    g.recolor_box((3, 0, 27), (3, 2, 29), "hair_black")
    g.recolor_box((-3, FACE, 27), (-2, FACE, 27), "eye_dark")
    g.recolor_box((1, FACE, 27), (2, FACE, 27), "eye_dark")
    g.recolor_box((-2, FACE, 25), (1, FACE, 25), "skin_brown_shadow")


def _detail_torso(g: VoxelGrid) -> None:
    g.recolor_box((-3, FRONT, 11), (2, FRONT, 20), "apron_cream")
    for x, z in APRON_STAINS:
        g.set((x, FRONT, z), "apron_stain")


def _detail_limbs(grids: dict[str, VoxelGrid]) -> None:
    grids["lower_arm_R"].recolor_box((-7, -1, 14), (-7, 0, 14), "led_green")
    for side, x0 in (("R", -4), ("L", 1)):
        # apron hangs over the thighs
        grids[f"upper_leg_{side}"].recolor_box((x0, FRONT, 7), (x0 + 2, FRONT, 10), "apron_cream")
        grids[f"lower_leg_{side}"].recolor_box((x0, FRONT, 2), (x0 + 2, BACK, 3), "pants_blue")
    grids["upper_leg_R"].recolor_box((-4, FRONT, 7), (-4, FRONT, 10), "pants_blue")
    grids["upper_leg_L"].recolor_box((3, FRONT, 7), (3, FRONT, 10), "pants_blue")
    grids["upper_leg_L"].set((1, FRONT, 8), "apron_stain")


def build() -> list[ModelSpec]:
    grids = build_body(OUTFIT)
    _detail_head(grids["head"])
    _detail_torso(grids["torso"])
    _detail_limbs(grids)
    return [assemble("noodle_vendor", grids)]
