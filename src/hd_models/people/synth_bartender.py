"""HD Street Vendor — Synth Bartender (Male): neon drink & noodle stall vendor.

Features a glowing translucent visor cap, utility vest over a bright work shirt,
stained culinary half-apron, LED menu badge, and a cybernetic drink-dispenser
right forearm with glowing fluid reservoirs.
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
    collar="apron_cream",
    torso="shirt_orange",
    belt="apron_stain",
    legs="pants_blue",
    boots="shoe_brown",
    upper_arm_R="shirt_orange",
    lower_arm_R="chrome_dark",
    hand_R="chrome",
    upper_arm_L="shirt_orange",
    lower_arm_L="skin_brown",
    hand_L="skin_brown",
)

APRON_STAINS = (
    (-4, 29),
    (-3, 30),
    (2, 33),
    (3, 32),
    (-1, 27),
    (0, 27),
    (4, 28),
)


def detail_head(g: VoxelGrid) -> None:
    # Short faded hair with glowing neon visor brim
    g.recolor_box((-8, 0, 54), (7, HEAD_BACK, 63), "hair_black")
    g.recolor_box((-8, FACE, 60), (7, HEAD_BACK, 63), "hair_black")
    g.fill_box((-7, FACE - 2, 58), (6, FACE - 1, 59), "neon_magenta")
    g.recolor_box((-8, FACE, 58), (7, 1, 59), "bezel")
    paint_eyes(g, "eye_dark")
    paint_brows_and_mouth(g, "hair_black", "skin_brown_shadow")


def detail_torso(g: VoxelGrid) -> None:
    # Cream bib apron & neck straps over bright orange shirt
    g.recolor_box((-6, FRONT, 22), (5, FRONT, 39), "apron_cream")
    g.recolor_box((-5, FRONT, 40), (-4, FRONT, 44), "apron_cream")
    g.recolor_box((3, FRONT, 40), (4, FRONT, 44), "apron_cream")
    # Apron waist ties wrapping to the back
    g.recolor_box((-8, FRONT, 28), (7, BACK, 29), "apron_stain")
    for x, z in APRON_STAINS:
        g.set((x, FRONT, z), "apron_stain")
    # Illuminated digital name/menu badge on upper chest
    g.fill_box((2, FRONT - 1, 40), (5, FRONT - 1, 42), "bezel")
    g.recolor_box((3, FRONT - 1, 41), (4, FRONT - 1, 41), "neon_cyan")


def detail_limbs(grids: dict[str, VoxelGrid]) -> None:
    # Cybernetic drink-mixer right forearm with twin glowing fluid tubes
    grids["lower_arm_R"].recolor_box((-13, FRONT, 27), (-12, FRONT, 32), "neon_cyan")
    grids["lower_arm_R"].recolor_box((-11, FRONT, 27), (-10, FRONT, 32), "led_amber")
    # Rolled sleeve cuff on left arm + wrist order terminal
    grids["upper_arm_L"].recolor_box((8, FRONT, 34), (13, BACK, 35), "apron_cream")
    grids["lower_arm_L"].recolor_box((13, -1, 28), (13, 1, 30), "led_green")
    # Apron skirt overhanging upper thighs
    for side, x0 in (("R", -8), ("L", 2)):
        grids[f"upper_leg_{side}"].recolor_box((x0, FRONT, 14), (x0 + 5, FRONT, 21), "apron_cream")
        grids[f"lower_leg_{side}"].recolor_box((x0, FRONT, 5), (x0 + 5, BACK, 7), "pants_blue")
    grids["upper_leg_R"].recolor_box((-8, FRONT, 14), (-7, FRONT, 21), "pants_blue")
    grids["upper_leg_L"].recolor_box((6, FRONT, 14), (7, FRONT, 21), "pants_blue")


def build() -> list[ModelSpec]:
    grids = build_body(OUTFIT)
    detail_head(grids["head"])
    detail_torso(grids["torso"])
    detail_limbs(grids)
    return [assemble("synth_bartender", grids)]
