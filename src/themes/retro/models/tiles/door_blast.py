"""Blast door: hazard-trimmed doorway in a bulkhead, two heavy leaves meeting on a stepped seam.

``door_blast_locked`` is the same door with a red status light.
"""

from themes.retro import details
from themes.retro.models.tiles._door import (
    LEAF_Y,
    OPEN_HI_X,
    OPEN_LO_X,
    OPEN_TOP,
    box_opening,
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


def _info(asset_id: str, led_key: str) -> AssetInfo:
    return AssetInfo(
        asset_id,
        "station",
        "tiles",
        footprint_cells=(1, 1),
        rig="door",
        connects=("+X", "-X"),
        lights=(LightSpec("light_status", PALETTE[led_key].hex, 0.8, 2.0),),
    )


INFO = _info("door_blast", "led_green")
INFO_LOCKED = _info("door_blast_locked", "led_red")
INFOS = (INFO, INFO_LOCKED)

STEP = 12  # the meeting line shifts 3 voxels every 12 voxels of height
JAMB = 4


def _seam_x(z: int) -> int:
    return 0 if (z // STEP) % 2 == 0 else 3


def _hazard_jambs(grid: VoxelGrid) -> None:
    for y in (-CORE - 1, CORE):
        left = (OPEN_LO_X - JAMB, y, 0), (OPEN_LO_X - 1, y, OPEN_TOP + JAMB)
        right = (OPEN_HI_X + 1, y, 0), (OPEN_HI_X + JAMB, y, OPEN_TOP + JAMB)
        lintel = (OPEN_LO_X - JAMB, y, OPEN_TOP + 1), (OPEN_HI_X + JAMB, y, OPEN_TOP + JAMB)
        for lo, hi in (left, right, lintel):
            grid.fill_box(lo, hi, "hull")
            details.hazard_stripes(grid, lo, hi)


def _in_half(x: int, z: int, left: bool) -> bool:
    return x < _seam_x(z) if left else x >= _seam_x(z)


def _leaf(left: bool) -> VoxelGrid:
    leaf = VoxelGrid()
    for z in range(0, OPEN_TOP + 1):
        for x in range(OPEN_LO_X, OPEN_HI_X + 1):
            if _in_half(x, z, left):
                leaf.fill_box((x, LEAF_Y[0], z), (x, LEAF_Y[1], z), "hull")
    trim_face_edges(leaf)
    band = (OPEN_LO_X + 1, LEAF_Y[0], 30), (OPEN_HI_X - 1, LEAF_Y[1], 41)
    details.hazard_stripes(leaf, *band)
    for z in (12, 58):
        for x in range(OPEN_LO_X + 4, OPEN_HI_X - 3, 4):
            if _in_half(x, z, left):
                for y in (LEAF_Y[0] - 1, LEAF_Y[1] + 1):
                    leaf.set((x, y, z), "rust_dark")
    return leaf


def build_parts(led_key: str) -> dict[str, VoxelGrid]:
    frame = doorway_frame(box_opening, led_key)
    _hazard_jambs(frame)
    return {"frame": frame, "leaf_l": _leaf(True), "leaf_r": _leaf(False)}


def _variants(info: AssetInfo, led_key: str) -> list[ModelSpec]:
    return retro_variants(
        info,
        build_parts(led_key),
        power_variants=True,
        pivots={"leaf_l": (-10.0, 0.0, 0.0), "leaf_r": (10.0, 0.0, 0.0)},
        parents={"leaf_l": "frame", "leaf_r": "frame"},
        markers=(status_marker(),),
    )


def build() -> list[ModelSpec]:
    return _variants(INFO, "led_green") + _variants(INFO_LOCKED, "led_red")
