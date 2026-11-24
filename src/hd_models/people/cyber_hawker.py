"""HD Street Vendor — Cyber Hawker (Male): black-market shard & cyber-optic peddler.

Wears a multi-pocketed tech trench coat with an open front lapel rack displaying
glowing data shards, a magnifying jeweler's cyber-loupe over the right eye, a
heavy tool utility belt, and a handheld price/diagnostic scanner.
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
    skin="skin_tan",
    head_top="cap_red",
    collar="jacket_trim",
    torso="jacket_dark",
    belt="belt_brown",
    legs="pants_dark",
    boots="boot_black",
    upper_arm_R="jacket_dark",
    lower_arm_R="jacket_dark",
    hand_R="glove_black",
    upper_arm_L="jacket_dark",
    lower_arm_L="chrome_dark",
    hand_L="chrome",
)


def detail_head(g: VoxelGrid) -> None:
    # Street beanie / visor cap
    g.recolor_box((-8, FACE, 59), (7, HEAD_BACK, 63), "cap_red")
    g.recolor_box((-8, FACE, 58), (7, HEAD_BACK, 59), "jacket_dark")
    # Dark sideburns and back hair under cap
    g.recolor_box((-8, 1, 50), (7, HEAD_BACK, 57), "hair_black")
    paint_eyes(g, "eye_dark")
    paint_brows_and_mouth(g, "hair_black", "skin_shadow")
    # Jeweler's multi-lens cyber-loupe strapped over right eye (-X)
    g.fill_box((-7, FACE - 2, 53), (-2, FACE, 57), "chrome_dark")
    g.recolor_box((-6, FACE - 2, 54), (-3, FACE - 2, 56), "neon_cyan")
    g.recolor_box((-8, FACE, 55), (7, 1, 55), "cable_black")


def detail_torso(g: VoxelGrid) -> None:
    # Open trench coat lapels revealing inner dark shirt + glowing shard rack
    g.recolor_box((-3, FRONT, 26), (2, FRONT, 44), "rack_black")
    g.recolor_box((-5, FRONT, 28), (-4, FRONT, 44), "jacket_trim")
    g.recolor_box((3, FRONT, 28), (4, FRONT, 44), "jacket_trim")
    # Inner coat pockets lined with glowing data shards for sale
    for z in (30, 34, 38, 42):
        g.set((-6, FRONT, z), "neon_cyan")
        g.set((-5, FRONT, z), "neon_magenta")
        g.set((4, FRONT, z), "neon_yellow")
        g.set((5, FRONT, z), "led_green")
    # Utility belt pouches and chrome buckle
    g.recolor_box((-2, FRONT, 24), (1, FRONT, 25), "chrome")
    g.fill_box((-7, FRONT - 1, 24), (-4, FRONT - 1, 26), "scrap_brown")
    g.fill_box((3, FRONT - 1, 24), (6, FRONT - 1, 26), "scrap_brown")
    # Compact merchant battery pack on upper back
    g.fill_box((-4, BACK + 1, 32), (3, BACK + 2, 42), "deck_grey")
    g.recolor_box((-2, BACK + 2, 39), (1, BACK + 2, 40), "led_amber")


def detail_limbs(grids: dict[str, VoxelGrid]) -> None:
    # Cybernetic left forearm with glowing diagnostic strip
    grids["lower_arm_L"].recolor_box((10, FRONT, 28), (11, FRONT, 32), "neon_cyan")
    # Handheld shard scanner in right hand
    grids["lower_arm_R"].fill_box((-13, FRONT - 2, 22), (-10, FRONT - 1, 25), "deck_grey")
    grids["lower_arm_R"].recolor_box((-12, FRONT - 2, 24), (-11, FRONT - 2, 25), "led_green")
    # Trench coat tails & cargo pockets on upper legs
    for side, x0 in (("R", -8), ("L", 2)):
        leg = grids[f"upper_leg_{side}"]
        leg.recolor_box((x0, FRONT, 14), (x0 + 5, BACK, 21), "jacket_dark")
        leg.recolor_box((x0, FRONT, 14), (x0 + 5, FRONT, 14), "jacket_trim")
        grids[f"lower_leg_{side}"].recolor_box((x0, FRONT, 6), (x0 + 5, BACK, 7), "chrome_dark")


def build() -> list[ModelSpec]:
    grids = build_body(OUTFIT)
    detail_head(grids["head"])
    detail_torso(grids["torso"])
    detail_limbs(grids)
    return [assemble("cyber_hawker", grids)]
