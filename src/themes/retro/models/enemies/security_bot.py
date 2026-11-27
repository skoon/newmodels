"""Security bot: a boxy biped on the HD skeleton, dark plating, hazard shoulder flashes, red visor."""

from themes.retro import details
from themes.retro.templates.hd_body import (
    CHARACTER_WEAR,
    Outfit,
    build_body,
    humanoid_variants,
    mirror_part,
)
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo, LightSpec
from voxelkit.model import Marker, ModelSpec

LAMP_COLOUR = "#ffe6bf"  # warm white
INFO = AssetInfo(
    "security_bot",
    "station",
    "enemies",
    footprint_cells=(1, 1),
    rig="humanoid",
    lights=(LightSpec("light_lamp", LAMP_COLOUR, 1.2, 4.0),),
)
OUTFIT = Outfit("hull", "hull_dark", "hull_dark", "steel_dark", "dome_amber", skin="hull", hair="hull_dark")
LAMP_MARKER = Marker("light_lamp", (-13.5, -4.0, 55.0), parent="arm_r")


def _robot_head() -> VoxelGrid:
    """A square helmet-head with a red visor slit and a dark chin grille."""
    g = VoxelGrid()
    g.fill_box((-6, -6, 52), (5, 5, 63), "hull")
    g.fill_box((-6, -6, 52), (5, 5, 53), "hull_dark")
    g.fill_box((-6, -6, 62), (5, 5, 63), "hull_dark")
    g.fill_box((-5, -7, 57), (4, -7, 59), "bezel")
    g.fill_box((-4, -7, 58), (3, -7, 58), "eye_red")
    for x in range(-4, 4, 2):
        g.fill_box((x, -7, 54), (x, -7, 55), "grate")
    g.fill_box((3, 2, 64), (3, 2, 66), "steel")  # antenna stub
    return g


def _shoulder_block(arm: VoxelGrid) -> None:
    """Bulky dark shoulder armour with a hazard flash on its outer face."""
    arm.fill_box((-17, -5, 44), (-11, 4, 52), "hull_dark")
    arm.fill_box((-17, -5, 44), (-17, 4, 51), "hull")
    details.hazard_stripes(arm, (-17, -5, 44), (-17, 4, 51), period=4)


def _lamp(arm: VoxelGrid) -> None:
    arm.fill_box((-16, -5, 53), (-12, -2, 55), "bezel")
    arm.fill_box((-15, -6, 54), (-13, -6, 55), "dome_amber")


def _chest(torso: VoxelGrid) -> None:
    torso.fill_box((-9, -7, 38), (8, -7, 49), "hull_dark")
    torso.fill_box((-7, -7, 40), (6, -7, 47), "hull")
    for z in (41, 43, 45):
        torso.fill_box((-5, -7, z), (4, -7, z), "grate")
    torso.fill_box((-8, 6, 37), (7, 9, 50), "hull_dark")  # power pack


def build_parts() -> dict[str, VoxelGrid]:
    body = build_body(OUTFIT)
    body["head"] = _robot_head()
    _shoulder_block(body["arm_r"])
    body["arm_l"] = mirror_part(body["arm_r"])
    _lamp(body["arm_r"])
    _chest(body["torso"])
    return body


def build() -> list[ModelSpec]:
    return humanoid_variants(INFO, build_parts(), wear=CHARACTER_WEAR, markers=(LAMP_MARKER,))
