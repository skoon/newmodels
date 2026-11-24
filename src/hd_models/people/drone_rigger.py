"""HD Hacker — Drone Rigger (Male): hardware hacker & tactical drone controller.

Wears an olive/teal tactical chest harness, a backpack telemetry transmitter
with dual vertical Whip antennas, an AR targeting monocle with boom mic, and a
heavy forearm drone-command console.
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
    head_top="hair_black",
    collar="hoodie_dark",
    torso="hoodie_teal",
    belt="belt_brown",
    legs="pants_olive",
    boots="boot_black",
    upper_arm_R="hoodie_teal",
    lower_arm_R="hoodie_dark",
    hand_R="glove_black",
    upper_arm_L="hoodie_teal",
    lower_arm_L="deck_grey",
    hand_L="glove_black",
)


def detail_head(g: VoxelGrid) -> None:
    # Close-cropped tech cut + headset band over crown
    g.recolor_box((-8, 0, 54), (7, HEAD_BACK, 63), "hair_black")
    g.recolor_box((-8, -2, 61), (7, 1, 63), "chrome_dark")
    paint_eyes(g, "eye_dark")
    paint_brows_and_mouth(g, "hair_black", "skin_shadow")
    # Glowing green AR targeting monocle over left eye (+X) + boom mic
    g.fill_box((1, FACE - 1, 53), (6, FACE, 57), "led_green")
    g.recolor_box((1, FACE - 1, 57), (6, FACE, 57), "chrome_dark")
    g.fill_box((5, FACE - 1, 50), (7, 0, 51), "chrome_dark")
    g.set((3, FACE - 1, 50), "led_amber")


def detail_torso(g: VoxelGrid) -> None:
    # Tactical rigger chest harness over teal hoodie
    g.recolor_box((-6, FRONT, 28), (5, FRONT, 41), "armor_grey")
    g.recolor_box((-7, FRONT, 38), (-5, BACK, 44), "belt_brown")
    g.recolor_box((4, FRONT, 38), (6, BACK, 44), "belt_brown")
    # Chest drone-link status indicators
    g.recolor_box((-3, FRONT, 35), (2, FRONT, 38), "bezel")
    g.set((-2, FRONT, 36), "led_green")
    g.set((0, FRONT, 36), "led_green")
    g.set((1, FRONT, 36), "led_amber")
    # Backpack drone telemetry transceiver & twin vertical antennas (stays z <= 47)
    g.fill_box((-5, BACK + 1, 28), (4, BACK + 3, 42), "deck_grey")
    g.recolor_box((-3, BACK + 3, 31), (2, BACK + 3, 39), "rack_black")
    g.recolor_box((-2, BACK + 3, 36), (1, BACK + 3, 37), "led_green")
    # Twin whip antennas rising behind shoulders up to z=47
    g.fill_box((-4, BACK + 2, 43), (-3, BACK + 2, 47), "chrome")
    g.fill_box((2, BACK + 2, 43), (3, BACK + 2, 47), "chrome")
    g.set((-4, BACK + 2, 47), "laser_red")
    g.set((3, BACK + 2, 47), "laser_red")


def detail_limbs(grids: dict[str, VoxelGrid]) -> None:
    # Heavy drone-command gauntlet on left forearm (protrudes forward -Y)
    grids["lower_arm_L"].fill_box((8, FRONT - 2, 27), (13, FRONT - 1, 33), "deck_grey")
    grids["lower_arm_L"].recolor_box((9, FRONT - 2, 28), (12, FRONT - 2, 32), "neon_cyan")
    grids["lower_arm_L"].set((10, FRONT - 2, 30), "led_amber")
    # Fingerless rigger gloves
    grids["lower_arm_R"].recolor_box((-14, FRONT, 22), (-9, BACK - 1, 23), "skin_tan")
    grids["lower_arm_L"].recolor_box((8, FRONT, 22), (13, BACK - 1, 23), "skin_tan")
    # Knee pads on cargo pants
    for side, x0 in (("R", -8), ("L", 2)):
        grids[f"upper_leg_{side}"].recolor_box((x0 + 1, FRONT, 10), (x0 + 4, FRONT, 13), "armor_grey")
        grids[f"lower_leg_{side}"].recolor_box((x0, FRONT, 6), (x0 + 5, BACK, 9), "pants_olive")


def build() -> list[ModelSpec]:
    grids = build_body(OUTFIT)
    detail_head(grids["head"])
    detail_torso(grids["torso"])
    detail_limbs(grids)
    return [assemble("drone_rigger", grids)]
