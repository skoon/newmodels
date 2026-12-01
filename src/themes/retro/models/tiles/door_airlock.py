"""Airlock door: chamfered doorway with a heavy dark surround and a single leaf that rises."""

from themes.retro.models.tiles._door import (
    LEAF_Y,
    OPEN_HI_X,
    OPEN_LO_X,
    OPEN_TOP,
    doorway_frame,
    status_marker,
    trim_face_edges,
)
from themes.retro.models.tiles._wall import CORE
from themes.retro.palette import PALETTE
from themes.retro.variants import retro_variants
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo, LightSpec
from voxelkit.model import ModelSpec

INFO = AssetInfo(
    "door_airlock",
    "station",
    "tiles",
    footprint_cells=(1, 1),
    rig="door",
    connects=("+X", "-X"),
    lights=(LightSpec("light_status", PALETTE["led_amber"].hex, 0.8, 2.0),),
)

CHAMFER = 8
SURROUND = 4


def _in_opening(x: int, z: int) -> bool:
    if not (OPEN_LO_X <= x <= OPEN_HI_X and 0 <= z <= OPEN_TOP):
        return False
    cut = z - (OPEN_TOP - CHAMFER)
    return cut <= 0 or OPEN_LO_X + cut <= x <= OPEN_HI_X - cut


def _surround(frame: VoxelGrid) -> None:
    """A dark chamfered surround standing two voxels proud of both faces."""
    for x in range(OPEN_LO_X - SURROUND, OPEN_HI_X + SURROUND + 1):
        for z in range(0, OPEN_TOP + SURROUND + 1):
            if _in_opening(x, z):
                continue
            near = any(
                _in_opening(x + dx, z + dz)
                for dx in range(-SURROUND, SURROUND + 1)
                for dz in range(-SURROUND, SURROUND + 1)
            )
            if near:
                for y0, y1 in ((-CORE - 2, -CORE - 1), (CORE, CORE + 1)):
                    frame.fill_box((x, y0, z), (x, y1, z), "hull_dark")


def _leaf() -> VoxelGrid:
    leaf = VoxelGrid()
    for x in range(OPEN_LO_X, OPEN_HI_X + 1):
        for z in range(0, OPEN_TOP + 1):
            if _in_opening(x, z):
                leaf.fill_box((x, LEAF_Y[0], z), (x, LEAF_Y[1], z), "hull")
    for z in range(4, OPEN_TOP - CHAMFER, 8):
        for y in LEAF_Y:
            leaf.recolor_box((OPEN_LO_X, y, z), (OPEN_HI_X, y, z), "hull_dark")
    trim_face_edges(leaf)
    for y in LEAF_Y:
        leaf.fill_box((-6, y, 44), (5, y, 57), "bezel")
    leaf.fill_box((-4, LEAF_Y[0], 46), (3, LEAF_Y[1], 55), "glass_dark")
    return leaf


def build_parts() -> dict[str, VoxelGrid]:
    frame = doorway_frame(_in_opening, "led_amber")
    _surround(frame)
    return {"frame": frame, "leaf": _leaf()}


def build() -> list[ModelSpec]:
    return retro_variants(
        INFO,
        build_parts(),
        power_variants=True,
        pivots={"leaf": (0.0, 0.0, 0.0)},
        parents={"leaf": "frame"},
        markers=(status_marker(),),
    )
