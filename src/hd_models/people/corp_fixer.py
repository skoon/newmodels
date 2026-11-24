"""HD Business Person — Corp Fixer (Male): street-level corporate dealmaker & broker.

Wears a high-collared slate synth-overcoat over a dark dress shirt, frameless
glowing cyan AR glasses, a neural ear-link, and a wrist holo-communicator.
"""

from hd_models.people.base_body import (
    BACK,
    FACE,
    FRONT,
    HEAD_BACK,
    Outfit,
    assemble,
    build_body,
    paint_brows_and_mouth,
    paint_eyes,
)
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

OUTFIT = Outfit(
    skin="skin_brown",
    head_top="hair_black",
    collar="corp_plate",
    torso="corp_plate",
    belt="belt_brown",
    legs="pants_dark",
    boots="shoe_brown",
    upper_arm_R="corp_plate",
    lower_arm_R="corp_plate",
    hand_R="skin_brown",
    upper_arm_L="corp_plate",
    lower_arm_L="corp_plate",
    hand_L="skin_brown",
)


def detail_head(g: VoxelGrid) -> None:
    # Parted business haircut
    g.recolor_box((-8, 0, 53), (7, HEAD_BACK, 63), "hair_black")
    g.recolor_box((-8, FACE, 59), (7, HEAD_BACK, 63), "hair_black")
    g.recolor_box((-5, FACE, 60), (-4, 2, 63), "skin_brown_shadow")
    paint_eyes(g, "eye_dark")
    paint_brows_and_mouth(g, "hair_black", "skin_brown_shadow")
    # Sleek frameless cyan AR glasses across eyes + neural ear-link
    g.fill_box((-6, FACE - 1, 54), (-2, FACE - 1, 56), "neon_cyan")
    g.fill_box((1, FACE - 1, 54), (5, FACE - 1, 56), "neon_cyan")
    g.fill_box((-2, FACE - 1, 55), (1, FACE - 1, 55), "chrome")
    g.set((-8, 0, 53), "led_amber")


def detail_torso(g: VoxelGrid) -> None:
    # High upturned coat collar with glowing cyan trim wire
    g.fill_box((-6, -2, 45), (-5, BACK, 47), "corp_plate")
    g.fill_box((4, -2, 45), (5, BACK, 47), "corp_plate")
    g.set((-6, -2, 47), "neon_cyan")
    g.set((5, -2, 47), "neon_cyan")
    # Inner dark dress shirt & gold/amber bolo tie clasp
    g.recolor_box((-2, FRONT, 26), (1, FRONT, 44), "rack_black")
    g.recolor_box((-1, FRONT, 32), (0, FRONT, 42), "corp_white")
    g.recolor_box((-1, FRONT, 39), (0, FRONT, 40), "led_amber")
    # Tailored coat seam pockets & belt buckle
    g.recolor_box((-7, FRONT, 29), (-4, FRONT, 30), "corp_navy")
    g.recolor_box((3, FRONT, 29), (6, FRONT, 30), "corp_navy")
    g.recolor_box((-2, FRONT, 24), (1, FRONT, 25), "chrome")


def detail_limbs(grids: dict[str, VoxelGrid]) -> None:
    # Left wrist holo-communicator projecting an amber call icon
    grids["lower_arm_L"].recolor_box((8, FRONT, 26), (13, BACK, 27), "chrome_dark")
    grids["lower_arm_L"].fill_box((9, FRONT - 1, 26), (12, FRONT - 1, 28), "led_amber")
    # Right wrist luxury chronometer
    grids["lower_arm_R"].recolor_box((-14, FRONT, 26), (-9, BACK, 26), "chrome")
    # Overcoat tails extending onto upper thighs
    for side, x0 in (("R", -8), ("L", 2)):
        grids[f"upper_leg_{side}"].recolor_box((x0, FRONT, 15), (x0 + 5, BACK, 21), "corp_plate")
        grids[f"lower_leg_{side}"].recolor_box((x0, FRONT, 5), (x0 + 5, BACK, 9), "pants_dark")


def build() -> list[ModelSpec]:
    grids = build_body(OUTFIT)
    detail_head(grids["head"])
    detail_torso(grids["torso"])
    detail_limbs(grids)
    return [assemble("corp_fixer", grids)]
