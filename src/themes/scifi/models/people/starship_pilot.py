"""Starship pilot: navy pressurized flight suit, orange survival harness, and comms headset."""

from themes.scifi.templates.base_character import (
    BACK,
    FACE,
    FRONT,
    Outfit,
    assemble,
    build_body,
)
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

OUTFIT = Outfit(
    skin="skin_space",
    head_top="hair_pilot",
    collar="suit_navy",
    torso="suit_navy",
    belt="seal_rubber",
    legs="suit_navy",
    boots="carbon_black",
    upper_arm_R="suit_navy",
    lower_arm_R="suit_navy",
    hand_R="carbon_black",
    upper_arm_L="suit_navy",
    lower_arm_L="suit_navy",
    hand_L="carbon_black",
)


def _detail_head(g: VoxelGrid) -> None:
    # Flight hair cropped short
    g.recolor_box((-4, 0, 27), (3, 2, 30), "hair_pilot")
    # Eyes
    g.recolor_box((-3, FACE, 27), (-2, FACE, 27), "eye_dark")
    g.recolor_box((1, FACE, 27), (2, FACE, 27), "eye_dark")
    # Comms earpiece and boom mic on character's left
    g.recolor_box((3, 0, 26), (3, 1, 28), "carbon_black")
    g.recolor_box((1, FACE, 25), (3, FACE, 25), "carbon_black")
    # Green HUD monocle eyepiece over left eye
    g.set((1, FACE, 27), "terminal_green")


def _detail_torso(g: VoxelGrid) -> None:
    # Orange high-visibility flight harness straps
    g.recolor_box((-3, FRONT, 13), (-3, FRONT, 22), "hazard_orange")
    g.recolor_box((2, FRONT, 13), (2, FRONT, 22), "hazard_orange")
    g.recolor_box((-3, FRONT, 16), (2, FRONT, 16), "hazard_orange")
    # Life-support umbilical connector
    g.recolor_box((-1, FRONT, 14), (0, FRONT, 14), "hull_grey")


def _detail_limbs(grids: dict[str, VoxelGrid]) -> None:
    # Forearm flight computer tablet on left arm
    grids["lower_arm_L"].recolor_box((4, FRONT, 14), (6, FRONT, 16), "hull_grey")
    grids["lower_arm_L"].recolor_box((5, FRONT, 15), (5, FRONT, 15), "terminal_green")
    # High-G G-suit leg bladders
    for side, x0 in (("R", -4), ("L", 1)):
        grids[f"upper_leg_{side}"].recolor_box((x0, FRONT, 6), (x0 + 2, FRONT, 9), "suit_trim")
        grids[f"lower_leg_{side}"].recolor_box((x0, FRONT, 4), (x0 + 2, FRONT, 6), "suit_trim")


def build() -> list[ModelSpec]:
    grids = build_body(OUTFIT)
    _detail_head(grids["head"])
    _detail_torso(grids["torso"])
    _detail_limbs(grids)
    return [assemble("starship_pilot", grids)]
