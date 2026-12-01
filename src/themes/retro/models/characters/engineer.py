"""Engineer: yellow suit with black hazard panels, amber dome, tool-rig pack with a folded welding arm."""

from themes.retro.palette import PALETTE
from themes.retro.templates.hd_body import (
    CHARACTER_WEAR,
    DOME_MARKER,
    Outfit,
    add_dome_helmet,
    build_body,
    humanoid_variants,
)
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo, LightSpec
from voxelkit.model import ModelSpec

INFO = AssetInfo(
    "engineer",
    "shared",
    "characters",
    rig="humanoid",
    lights=(LightSpec("light_dome", PALETTE["dome_amber"].hex, 0.8, 2.0),),
)
OUTFIT = Outfit("suit_yellow", "hazard_black", "rubber", "hull_dark", "dome_amber", skin="skin_dark")


def _hazard_panels(body: dict[str, VoxelGrid]) -> None:
    """Black side panels on the torso and a black stripe down each shin."""
    for x0, x1 in ((-10, -9), (8, 9)):
        body["torso"].recolor_box((x0, -6, 36), (x1, 5, 49), "hazard_black")
    body["shin_r"].recolor_box((-8, -4, 6), (-8, 3, 13), "hazard_black")
    body["shin_l"].recolor_box((7, -4, 6), (7, 3, 13), "hazard_black")


def _tool_rig(torso: VoxelGrid) -> None:
    """A dark pack frame with a folded two-segment welding arm standing behind the right shoulder."""
    torso.fill_box((-7, 6, 36), (6, 10, 50), "hull_dark")
    torso.fill_box((-5, 11, 38), (4, 11, 48), "steel_dark")
    torso.fill_box((-9, 8, 42), (-8, 9, 50), "steel")  # lower segment, beside the pack
    torso.fill_box((-9, 8, 51), (-8, 9, 53), "rust_dark")  # elbow joint
    torso.fill_box((-9, 9, 54), (-8, 10, 62), "steel")  # upper segment, folded up
    torso.fill_box((-9, 10, 63), (-8, 11, 64), "led_amber")  # torch tip


def _tool_belt(pelvis: VoxelGrid) -> None:
    pelvis.recolor_box((-8, -5, 31), (7, 4, 33), "rust_dark")
    for x0 in (-7, 3):
        pelvis.fill_box((x0, -7, 27), (x0 + 3, -6, 32), "hull_dark")
        pelvis.fill_box((x0, -7, 31), (x0 + 3, -7, 32), "rust_dark")
    pelvis.fill_box((8, -2, 27), (9, 1, 31), "hull_dark")
    pelvis.fill_box((8, 2, 24), (9, 2, 31), "steel")  # wrench on the left hip, clear of the arm


def build_parts() -> dict[str, VoxelGrid]:
    body = build_body(OUTFIT)
    _hazard_panels(body)
    _tool_rig(body["torso"])
    _tool_belt(body["pelvis"])
    add_dome_helmet(body["head"], OUTFIT.dome, "hull_dark")
    return body


def build() -> list[ModelSpec]:
    return humanoid_variants(INFO, build_parts(), wear=CHARACTER_WEAR, markers=(DOME_MARKER,))
