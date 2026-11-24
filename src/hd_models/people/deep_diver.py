"""HD Hacker — Deep Diver (Male): full-immersion cyberspace icebreaker netrunner.

Clad in a sleek dark thermal dive suit lined with glowing cyan coolant channels,
a full wrap-around VR neural dive crown, a spinal heat-exchanger rig, and dual
forearm icebreaker terminals.
"""

from hd_models.people.base_body import (
    BACK,
    FACE,
    FRONT,
    HEAD_BACK,
    Outfit,
    assemble,
    build_body,
)
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

OUTFIT = Outfit(
    skin="skin_pale",
    head_top="helmet_black",
    collar="hoodie_dark",
    torso="rack_black",
    belt="hoodie_dark",
    legs="rack_black",
    boots="boot_black",
    upper_arm_R="rack_black",
    lower_arm_R="hoodie_dark",
    hand_R="glove_black",
    upper_arm_L="rack_black",
    lower_arm_L="hoodie_dark",
    hand_L="glove_black",
)


def detail_head(g: VoxelGrid) -> None:
    # Full neural dive helmet covering cranium, temples, and upper face
    g.recolor_box((-8, FACE, 53), (7, HEAD_BACK, 63), "helmet_black")
    g.recolor_box((-8, 0, 48), (7, HEAD_BACK, 53), "helmet_black")
    # Wrap-around glowing cyan VR visor band with magenta data core
    g.fill_box((-8, FACE - 1, 54), (7, FACE, 57), "bezel")
    g.recolor_box((-7, FACE - 1, 55), (6, FACE - 1, 56), "neon_cyan")
    g.recolor_box((-1, FACE - 1, 55), (0, FACE - 1, 56), "neon_magenta")
    # Lower face breathing mask / neural jaw-jack
    g.recolor_box((-4, FACE, 48), (3, FACE, 50), "deck_grey")
    g.recolor_box((-2, FACE, 51), (1, FACE, 51), "skin_pale_shadow")


def detail_torso(g: VoxelGrid) -> None:
    # Thermal armor plates & glowing cyan coolant channels on chest
    g.recolor_box((-6, FRONT, 28), (5, FRONT, 42), "hoodie_dark")
    g.recolor_box((-1, FRONT, 27), (0, FRONT, 43), "neon_cyan")
    for z in (31, 35, 39):
        g.recolor_box((-5, FRONT, z), (-3, FRONT, z), "neon_cyan_off")
        g.recolor_box((2, FRONT, z), (4, FRONT, z), "neon_cyan_off")
    # Glowing core heart-monitor node
    g.recolor_box((-2, FRONT, 38), (1, FRONT, 39), "neon_magenta")
    # Belt data ports
    g.recolor_box((-3, FRONT, 24), (2, FRONT, 25), "deck_grey")
    g.set((-2, FRONT, 24), "led_green")
    g.set((1, FRONT, 24), "led_amber")
    # Spinal cryogenic heat-exchanger column on back (y=4..5, z=28..44)
    g.fill_box((-3, BACK + 1, 28), (2, BACK + 2, 44), "deck_grey")
    g.recolor_box((-1, BACK + 2, 30), (0, BACK + 2, 42), "neon_cyan")
    g.fill_box((-1, BACK + 1, 45), (0, BACK + 1, 47), "cable_black")


def detail_limbs(grids: dict[str, VoxelGrid]) -> None:
    # Dual wrist-mounted icebreaker decks
    grids["lower_arm_R"].fill_box((-15, -2, 27), (-14, 1, 32), "deck_grey")
    grids["lower_arm_R"].recolor_box((-15, -1, 28), (-15, 0, 31), "neon_cyan")
    grids["lower_arm_L"].fill_box((13, -2, 27), (14, 1, 32), "deck_grey")
    grids["lower_arm_L"].recolor_box((14, -1, 28), (14, 0, 31), "neon_magenta")
    # Suit seam lines down outer thighs and boots
    for side, x_seam in (("R", -8), ("L", 7)):
        grids[f"upper_leg_{side}"].recolor_box((x_seam, -1, 11), (x_seam, 0, 20), "neon_cyan_off")
        grids[f"lower_leg_{side}"].recolor_box((x_seam, -1, 3), (x_seam, 0, 8), "neon_cyan")


def build() -> list[ModelSpec]:
    grids = build_body(OUTFIT)
    detail_head(grids["head"])
    detail_torso(grids["torso"])
    detail_limbs(grids)
    return [assemble("deep_diver", grids)]
