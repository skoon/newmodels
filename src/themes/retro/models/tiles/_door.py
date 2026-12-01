"""Shared door pieces: a bulkhead with a doorway cut through it, leaf trim and a status light."""

from collections.abc import Callable

from themes.retro.models.tiles._wall import CORE, PLINTH_PROUD, build_wall
from voxelkit.grid import VoxelGrid
from voxelkit.model import Marker

OPEN_LO_X, OPEN_HI_X = -20, 19
OPEN_TOP = 71
LEAF_Y = (-4, 3)
LIGHT_Z = 80

InOpening = Callable[[int, int], bool]


def box_opening(x: int, z: int) -> bool:
    return OPEN_LO_X <= x <= OPEN_HI_X and 0 <= z <= OPEN_TOP


def doorway_frame(in_opening: InOpening, led_key: str) -> VoxelGrid:
    """A ``+X/-X`` bulkhead with the opening cut through, dark reveals and a status light."""
    grid = build_wall(("+X", "-X"))
    y_lo, y_hi = -CORE - PLINTH_PROUD, CORE - 1 + PLINTH_PROUD
    for x in range(OPEN_LO_X, OPEN_HI_X + 1):
        for z in range(0, OPEN_TOP + 1):
            if in_opening(x, z):
                grid.clear_box((x, y_lo, z), (x, y_hi, z))
    # dark reveals on the sides and soffit of the opening
    for x in range(OPEN_LO_X - 1, OPEN_HI_X + 2):
        for z in range(0, OPEN_TOP + 2):
            if in_opening(x, z):
                continue
            if any(in_opening(x + dx, z + dz) for dx, dz in ((1, 0), (-1, 0), (0, -1))):
                grid.recolor_box((x, -CORE, z), (x, CORE - 1, z), "hull_dark")
    status_light(grid, led_key)
    return grid


def status_light(grid: VoxelGrid, led_key: str) -> None:
    grid.fill_box((-3, -CORE - 2, LIGHT_Z - 2), (2, -CORE - 1, LIGHT_Z + 3), "hull_dark")
    grid.fill_box((-1, -CORE - 2, LIGHT_Z), (0, -CORE - 2, LIGHT_Z + 1), led_key)


def status_marker() -> Marker:
    return Marker("light_status", (0.0, float(-CORE - 3), float(LIGHT_Z + 1)), parent="frame")


def trim_face_edges(leaf: VoxelGrid, key: str = "hull_dark") -> None:
    """Recolour face-layer voxels on the leaf outline so leaf edges and seams read."""
    cells = {(x, z) for (x, y, z), _ in leaf.items() if y == LEAF_Y[0]}
    for x, z in cells:
        if any((x + dx, z + dz) not in cells for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            for y in LEAF_Y:
                leaf.set((x, y, z), key)
