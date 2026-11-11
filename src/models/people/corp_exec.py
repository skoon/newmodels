"""Corporate executive: tailored blazer, pencil skirt, bob, glasses and a tablet."""

from models.people.base_body import FACE, FRONT, Outfit, assemble, build_body
from models.people.female_body import earrings, feminize, long_hair, makeup
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

OUTFIT = Outfit(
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
    long_hair(g, "hair_black", hem_z=17)
    makeup(g)
    earrings(g)
    # slim frames across the brow
    g.recolor_box((-3, FACE, 28), (2, FACE, 28), "chrome")
    g.recolor_box((-3, FACE, 27), (-2, FACE, 27), "eye_dark")
    g.recolor_box((1, FACE, 27), (2, FACE, 27), "eye_dark")


def detail_torso(g: VoxelGrid) -> None:
    g.recolor_box((-1, FRONT, 20), (0, FRONT, 22), "corp_white")
    g.recolor_box((-2, FRONT, 22), (1, FRONT, 22), "corp_plate")
    g.recolor_box((-1, FRONT, 17), (0, FRONT, 19), "neon_magenta")
    g.recolor_box((-1, FRONT, 12), (0, FRONT, 12), "chrome")
    g.recolor_box((-4, FRONT, 13), (3, FRONT, 13), "corp_plate")


def detail_limbs(grids: dict[str, VoxelGrid]) -> None:
    for side, x0 in (("R", -4), ("L", 1)):
        skirt = grids[f"upper_leg_{side}"]
        skirt.recolor_box((x0, FRONT, 5), (x0 + 2, 1, 10), "corp_navy")
        skirt.recolor_box((x0, FRONT, 5), (x0 + 2, 1, 5), "corp_plate")
    # notebook held in the left hand
    grids["lower_arm_L"].fill_box((4, FRONT - 1, 12), (6, FRONT - 1, 13), "deck_grey")
    grids["lower_arm_L"].recolor_box((4, FRONT - 1, 13), (6, FRONT - 1, 13), "bezel")
    grids["lower_arm_R"].set((-7, -1, 14), "led_green")


def build() -> list[ModelSpec]:
    grids = build_body(OUTFIT)
    detail_head(grids["head"])
    detail_torso(grids["torso"])
    detail_limbs(grids)
    feminize(grids, OUTFIT)
    grids["torso"].recolor_box((-1, FRONT - 1, 19), (0, FRONT - 1, 20), "corp_white")
    return [assemble("corp_exec", grids)]
