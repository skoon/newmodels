"""Corporate security guard: sealed helmet with a visor slit, plated vest, clean uniform."""

from models.people.base_body import BACK, FACE, FRONT, Outfit, assemble, build_body
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

OUTFIT = Outfit(
    skin="helmet_black",
    head_top="helmet_black",
    collar="corp_plate",
    torso="corp_navy",
    belt="helmet_black",
    legs="corp_navy",
    boots="boot_black",
    upper_arm_R="corp_navy",
    lower_arm_R="corp_navy",
    hand_R="glove_black",
    upper_arm_L="corp_navy",
    lower_arm_L="corp_navy",
    hand_L="glove_black",
)


def _detail_head(g: VoxelGrid) -> None:
    g.recolor_box((-4, FACE, 27), (3, FACE, 27), "neon_magenta")
    g.recolor_box((-4, FACE + 1, 27), (-4, FACE + 1, 27), "neon_magenta")
    g.recolor_box((3, FACE + 1, 27), (3, FACE + 1, 27), "neon_magenta")
    g.recolor_box((-2, FACE, 24), (1, FACE, 25), "corp_plate")
    g.recolor_box((-1, FACE, 31), (0, 2, 31), "corp_plate")


def _detail_torso(g: VoxelGrid) -> None:
    g.recolor_box((-1, FRONT, 12), (0, FRONT, 12), "chrome")
    g.recolor_box((-4, FRONT, 15), (3, FRONT, 21), "corp_plate")
    g.recolor_box((-4, BACK, 15), (3, BACK, 21), "corp_plate")
    # corp chevron on the left breast
    for x, z in ((0, 19), (1, 20), (2, 19)):
        g.set((x, FRONT, z), "corp_white")


def _detail_limbs(grids: dict[str, VoxelGrid]) -> None:
    for side, x0, outer in (("R", -7, -7), ("L", 4, 6)):
        upper = grids[f"upper_arm_{side}"]
        upper.recolor_box((x0, FRONT, 21), (x0 + 2, BACK, 22), "corp_plate")
        upper.recolor_box((outer, -1, 18), (outer, 0, 19), "neon_magenta")
    for side, x0 in (("R", -4), ("L", 1)):
        grids[f"upper_leg_{side}"].recolor_box((x0, FRONT, 5), (x0 + 2, FRONT, 5), "corp_plate")
        grids[f"lower_leg_{side}"].recolor_box((x0, FRONT, 4), (x0 + 2, FRONT, 4), "corp_plate")
    # holster on the right thigh
    grids["upper_leg_R"].fill_box((-5, -1, 8), (-5, 0, 10), "helmet_black")


def build() -> list[ModelSpec]:
    grids = build_body(OUTFIT)
    _detail_head(grids["head"])
    _detail_torso(grids["torso"])
    _detail_limbs(grids)
    return [assemble("corp_guard", grids)]
