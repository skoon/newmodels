"""Netrunner: hood up, glowing visor band, cyberdeck on the back wired to the neck."""

from models.people.base_body import BACK, FACE, FRONT, Outfit, assemble, build_body
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

OUTFIT = Outfit(
    skin="skin_pale",
    head_top="hoodie_teal",
    collar="hoodie_dark",
    torso="hoodie_teal",
    belt="hoodie_dark",
    legs="pants_olive",
    boots="shoe_white",
    upper_arm_R="hoodie_teal",
    lower_arm_R="hoodie_teal",
    hand_R="glove_black",
    upper_arm_L="hoodie_teal",
    lower_arm_L="hoodie_teal",
    hand_L="glove_black",
)


def _detail_head(g: VoxelGrid) -> None:
    # hood wraps the top, back and sides, leaving the face open
    g.recolor_box((-4, FACE, 30), (3, 2, 30), "hoodie_teal")
    g.recolor_box((-4, 1, 24), (3, 2, 29), "hoodie_teal")
    g.recolor_box((-4, FACE, 24), (-4, 2, 29), "hoodie_teal")
    g.recolor_box((3, FACE, 24), (3, 2, 29), "hoodie_teal")
    g.recolor_box((-3, FACE, 29), (2, FACE, 29), "hoodie_dark")
    g.recolor_box((-3, FACE, 27), (2, FACE, 27), "neon_cyan")
    g.recolor_box((-1, FACE, 25), (0, FACE, 25), "skin_pale_shadow")


def _detail_torso(g: VoxelGrid) -> None:
    g.recolor_box((-2, FRONT, 14), (1, FRONT, 16), "hoodie_dark")
    g.recolor_box((1, FRONT, 20), (2, FRONT, 20), "neon_magenta")
    # cyberdeck strapped to the back, cabled into the neck port
    g.fill_box((-3, BACK + 1, 15), (2, BACK + 2, 21), "deck_grey")
    g.recolor_box((-2, BACK + 2, 19), (-1, BACK + 2, 19), "led_green")
    g.recolor_box((1, BACK + 2, 19), (1, BACK + 2, 19), "led_amber")
    g.recolor_box((-2, BACK + 2, 16), (1, BACK + 2, 17), "hoodie_dark")
    g.fill_box((0, BACK + 1, 22), (0, BACK + 1, 22), "cable_black")
    g.fill_box((0, BACK + 1, 23), (0, BACK + 1, 23), "neon_cyan")


def _detail_limbs(grids: dict[str, VoxelGrid]) -> None:
    # fingerless gloves
    grids["lower_arm_R"].recolor_box((-7, FRONT, 11), (-5, BACK, 11), "skin_pale")
    grids["lower_arm_L"].recolor_box((4, FRONT, 11), (6, BACK, 11), "skin_pale")
    # wrist display
    grids["lower_arm_L"].recolor_box((6, -1, 14), (6, 0, 15), "neon_cyan")
    for side, x0 in (("R", -4), ("L", 1)):
        grids[f"lower_leg_{side}"].recolor_box((x0, FRONT, 2), (x0 + 2, BACK, 3), "pants_olive")
        grids[f"lower_leg_{side}"].recolor_box((x0, FRONT - 1, 0), (x0 + 2, BACK, 0), "cable_black")


def build() -> list[ModelSpec]:
    grids = build_body(OUTFIT)
    _detail_head(grids["head"])
    _detail_torso(grids["torso"])
    _detail_limbs(grids)
    return [assemble("netrunner", grids)]
