"""Street merc: armored jacket, cyber eye and a chrome left arm."""

from models.people.base_body import BACK, FACE, FRONT, Outfit, assemble, build_body
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

OUTFIT = Outfit(
    skin="skin_tan",
    head_top="hair_black",
    collar="jacket_trim",
    torso="jacket_dark",
    belt="belt_brown",
    legs="pants_dark",
    boots="boot_black",
    upper_arm_R="jacket_dark",
    lower_arm_R="jacket_dark",
    hand_R="glove_black",
    upper_arm_L="chrome",
    lower_arm_L="chrome",
    hand_L="chrome_dark",
)


def _detail_head(g: VoxelGrid) -> None:
    g.recolor_box((-4, FACE, 30), (3, 2, 30), "hair_black")
    g.recolor_box((-4, 2, 26), (3, 2, 29), "hair_black")
    g.recolor_box((-4, 0, 27), (-4, 2, 29), "hair_black")
    g.recolor_box((3, 0, 27), (3, 2, 29), "hair_black")
    g.recolor_box((-1, FACE, 31), (0, 2, 31), "neon_magenta")
    g.recolor_box((-3, FACE, 27), (-2, FACE, 27), "eye_dark")
    g.recolor_box((-1, FACE, 25), (0, FACE, 25), "skin_shadow")
    # cyber eye on the character's left
    g.recolor_box((0, FACE, 26), (3, FACE, 28), "chrome")
    g.recolor_box((3, FACE, 26), (3, FACE + 1, 28), "chrome")
    g.recolor_box((1, FACE, 27), (2, FACE, 27), "neon_cyan")


def _detail_torso(g: VoxelGrid) -> None:
    g.recolor_box((-1, FRONT, 12), (0, FRONT, 12), "chrome")
    g.recolor_box((-4, FRONT, 13), (3, BACK, 13), "jacket_trim")
    g.recolor_box((-3, FRONT, 17), (2, FRONT, 21), "armor_grey")
    # glowing emblem on the back
    g.recolor_box((-2, BACK, 17), (1, BACK, 19), "neon_magenta")
    g.recolor_box((-1, BACK, 16), (0, BACK, 20), "neon_magenta")


def _detail_limbs(grids: dict[str, VoxelGrid]) -> None:
    grids["upper_arm_R"].recolor_box((-7, FRONT, 20), (-5, BACK, 20), "neon_magenta")
    grids["upper_arm_L"].recolor_box((4, FRONT, 22), (6, BACK, 22), "chrome_dark")
    grids["upper_arm_L"].recolor_box((6, -1, 18), (6, 0, 20), "neon_cyan")
    grids["lower_arm_L"].recolor_box((4, FRONT, 16), (6, BACK, 16), "chrome_dark")
    grids["lower_arm_L"].recolor_box((6, -1, 13), (6, 0, 14), "neon_cyan")
    for side, x0 in (("R", -4), ("L", 1)):
        # knee pad spans the joint
        grids[f"upper_leg_{side}"].recolor_box((x0, FRONT, 5), (x0 + 2, FRONT, 5), "armor_grey")
        grids[f"lower_leg_{side}"].recolor_box((x0, FRONT, 4), (x0 + 2, FRONT, 4), "armor_grey")


def build() -> list[ModelSpec]:
    grids = build_body(OUTFIT)
    _detail_head(grids["head"])
    _detail_torso(grids["torso"])
    _detail_limbs(grids)
    return [assemble("street_merc", grids)]
