"""HD Business Person — Corp Director (Male): Zaibatsu board executive.

Wears a sharp double-breasted corporate navy suit with chrome shoulder trim,
crisp white dress collar, glowing magenta silk neural-tie, amber cyber-optic
monocle, and carries an encrypted executive data-briefcase.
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
    skin="skin_pale",
    head_top="hair_black",
    collar="corp_white",
    torso="corp_navy",
    belt="helmet_black",
    legs="corp_navy",
    boots="helmet_black",
    upper_arm_R="corp_navy",
    lower_arm_R="corp_navy",
    hand_R="skin_pale",
    upper_arm_L="corp_navy",
    lower_arm_L="corp_navy",
    hand_L="skin_pale",
)


def detail_head(g: VoxelGrid) -> None:
    # Slicked-back executive hair with silver/chrome temple streaks
    g.recolor_box((-8, 0, 53), (7, HEAD_BACK, 63), "hair_black")
    g.recolor_box((-8, FACE, 60), (7, HEAD_BACK, 63), "hair_black")
    g.recolor_box((-8, 0, 55), (-8, 3, 58), "chrome")
    g.recolor_box((7, 0, 55), (7, 3, 58), "chrome")
    paint_eyes(g, "eye_dark")
    paint_brows_and_mouth(g, "hair_black", "skin_pale_shadow")
    # Golden/amber cyber-optic monocle on right eye (-X)
    g.recolor_box((-6, FACE, 54), (-3, FACE, 56), "led_amber")
    g.recolor_box((-6, FACE, 56), (-3, FACE, 56), "chrome")


def detail_torso(g: VoxelGrid) -> None:
    # Crisp white shirt V-neck & glowing magenta silk tie
    g.recolor_box((-3, FRONT, 38), (2, FRONT, 44), "corp_white")
    g.recolor_box((-2, FRONT, 35), (1, FRONT, 37), "corp_white")
    g.recolor_box((-1, FRONT, 29), (0, FRONT, 43), "neon_magenta")
    # Tailored suit lapels & double-breasted chrome buttons
    g.recolor_box((-5, FRONT, 34), (-3, FRONT, 43), "corp_plate")
    g.recolor_box((2, FRONT, 34), (4, FRONT, 43), "corp_plate")
    for z in (28, 32, 36):
        g.set((-3, FRONT, z), "chrome")
        g.set((2, FRONT, z), "chrome")
    # Glowing cyan corporate lapel pin & chrome belt buckle
    g.set((3, FRONT, 41), "neon_cyan")
    g.recolor_box((-2, FRONT, 24), (1, FRONT, 25), "chrome")


def detail_limbs(grids: dict[str, VoxelGrid]) -> None:
    # Chrome shoulder epaulet trim & white shirt cuff links
    for side, x0 in (("R", -14), ("L", 8)):
        grids[f"upper_arm_{side}"].recolor_box((x0, FRONT, 43), (x0 + 5, BACK, 44), "corp_plate")
        grids[f"lower_arm_{side}"].recolor_box((x0, FRONT, 26), (x0 + 5, BACK, 26), "corp_white")
    # Encrypted data-pad / slim briefcase carried in front of left hand (-Y)
    grids["lower_arm_L"].fill_box((8, FRONT - 2, 22), (13, FRONT - 1, 26), "deck_grey")
    grids["lower_arm_L"].recolor_box((9, FRONT - 2, 23), (12, FRONT - 2, 25), "bezel")
    grids["lower_arm_L"].set((10, FRONT - 2, 24), "neon_cyan")
    # Tailored trouser creases
    for side, x0 in (("R", -8), ("L", 2)):
        grids[f"upper_leg_{side}"].recolor_box((x0 + 2, FRONT, 10), (x0 + 3, FRONT, 21), "corp_plate")
        grids[f"lower_leg_{side}"].recolor_box((x0, FRONT, 5), (x0 + 5, BACK, 9), "corp_navy")


def build() -> list[ModelSpec]:
    grids = build_body(OUTFIT)
    detail_head(grids["head"])
    detail_torso(grids["torso"])
    detail_limbs(grids)
    return [assemble("corp_director", grids)]
