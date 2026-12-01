"""Shared bulkhead builder: a 32x32 core plus an arm to the cell edge for each connected side.

Every piece gets the same face detailing as the look-target ``wall_straight``: panel seams on a
16-voxel grid (in cell coordinates, so seams line up across neighbouring tiles), rivet rows,
a raised hazard plinth and a dark capping rail with a grey top.
"""

import math

from themes.retro import details
from themes.retro.conventions import HALF_CELL, WALL_HEIGHT_VOXELS
from voxelkit.grid import Coord, VoxelGrid

CORE = 16  # the core spans -CORE..CORE-1 on x and y
TOP = WALL_HEIGHT_VOXELS - 1
PLINTH_TOP = 7
PLINTH_PROUD = 2
CAP_LO = TOP - 3
SEAM_SPACING = 16
SEAM_ZS = frozenset({24, 40, 56, 72, 88})
SEAM_Z_RANGE = (9, 90)
RIVET_ZS = (12, 84)

_SIDE_DIRS: dict[str, tuple[int, int]] = {"+X": (1, 0), "-X": (-1, 0), "+Y": (0, 1), "-Y": (0, -1)}


def _in_cell(x: int, y: int) -> bool:
    return -HALF_CELL <= x < HALF_CELL and -HALF_CELL <= y < HALF_CELL


def wall_footprint(connects: tuple[str, ...]) -> set[tuple[int, int]]:
    """(x, y) columns of the core plus an arm to the cell edge for each side in ``connects``."""
    unknown = [side for side in connects if side not in _SIDE_DIRS]
    if unknown:
        raise ValueError(f"wall connects must be drawn from {sorted(_SIDE_DIRS)}, got {unknown}")
    x_lo = -HALF_CELL if "-X" in connects else -CORE
    x_hi = HALF_CELL - 1 if "+X" in connects else CORE - 1
    y_lo = -HALF_CELL if "-Y" in connects else -CORE
    y_hi = HALF_CELL - 1 if "+Y" in connects else CORE - 1
    cols = {(x, y) for x in range(x_lo, x_hi + 1) for y in range(-CORE, CORE)}
    cols |= {(x, y) for x in range(-CORE, CORE) for y in range(y_lo, y_hi + 1)}
    return cols


def _grown(cols: set[tuple[int, int]], r: int) -> set[tuple[int, int]]:
    """Columns within Chebyshev distance ``r`` of the footprint, clipped to the cell."""
    out: set[tuple[int, int]] = set()
    for x, y in cols:
        for dx in range(-r, r + 1):
            for dy in range(-r, r + 1):
                if _in_cell(x + dx, y + dy):
                    out.add((x + dx, y + dy))
    return out


def _is_inner(cols: set[tuple[int, int]], x: int, y: int, r: int) -> bool:
    """True when every in-cell column within ``r`` is wall; beyond the cell edge counts as wall."""
    return all(
        (x + dx, y + dy) in cols or not _in_cell(x + dx, y + dy)
        for dx in range(-r, r + 1)
        for dy in range(-r, r + 1)
    )


def _face_dirs(cols: set[tuple[int, int]], x: int, y: int) -> list[tuple[int, int]]:
    """Outward directions where this column is an exposed face; cell edges are joins, not faces."""
    return [
        (dx, dy)
        for dx, dy in _SIDE_DIRS.values()
        if (x + dx, y + dy) not in cols and _in_cell(x + dx, y + dy)
    ]


def _along(x: int, y: int, d: tuple[int, int]) -> int:
    return x if d[1] != 0 else y


def _seams_and_rivets(grid: VoxelGrid, cols: set[tuple[int, int]]) -> None:
    z_lo, z_hi = SEAM_Z_RANGE
    for x, y in sorted(cols):
        dirs = _face_dirs(cols, x, y)
        if len(dirs) != 1:  # interior, or an outer corner column: leave untouched
            continue
        d = dirs[0]
        a = _along(x, y, d)
        for z in range(z_lo, z_hi + 1):
            if a % SEAM_SPACING == 0 or z in SEAM_ZS:
                grid.remove((x, y, z))
                grid.set((x - d[0], y - d[1], z), "hull_dark")
        if a % 8 == 4:
            for z in RIVET_ZS:
                grid.set((x + d[0], y + d[1], z), "rust_dark")


def _plinth(grid: VoxelGrid, cols: set[tuple[int, int]]) -> None:
    for x, y in _grown(cols, PLINTH_PROUD):
        grid.fill_box((x, y, 0), (x, y, PLINTH_TOP), "hull")
    span = (-HALF_CELL, -HALF_CELL, 0), (HALF_CELL - 1, HALF_CELL - 1, PLINTH_TOP)
    details.hazard_stripes(grid, *span)


def _cap(grid: VoxelGrid, cols: set[tuple[int, int]]) -> None:
    for x, y in _grown(cols, 1):
        grid.fill_box((x, y, CAP_LO), (x, y, TOP), "hull_dark")
    for x, y in cols:
        if _is_inner(cols, x, y, 3):
            grid.set((x, y, TOP), "hull")


def _cables(grid: VoxelGrid) -> None:
    """Three sagging cable runs on the -Y face, clamped every 32 voxels so they tile along x."""
    runs = (("cable_black", 54, 5), ("cable_red", 46, 6), ("cable_yellow", 38, 4))
    for key, base, sag in runs:
        for x in range(-HALF_CELL, HALF_CELL):
            t = ((x + HALF_CELL) % 32) / 32
            z = base - round(sag * math.sin(math.pi * t))
            grid.fill_box((x, -CORE - 2, z), (x, -CORE - 1, z + 1), key)
    z_lo = min(base - sag for _, base, sag in runs) - 1
    z_hi = max(base for _, base, _ in runs) + 2
    for cx in (-HALF_CELL, 0, HALF_CELL):
        lo: Coord = (max(cx - 1, -HALF_CELL), -CORE - 3, z_lo)
        hi: Coord = (min(cx + 1, HALF_CELL - 1), -CORE - 1, z_hi)
        if lo[0] <= hi[0]:
            grid.fill_box(lo, hi, "hull_dark")


def build_wall(connects: tuple[str, ...], *, cables: bool = False) -> VoxelGrid:
    """A full-height bulkhead piece for the connected sides (``+X``, ``-X``, ``+Y``, ``-Y``)."""
    cols = wall_footprint(connects)
    grid = VoxelGrid()
    for x, y in cols:
        grid.fill_box((x, y, 0), (x, y, TOP), "hull")
    _seams_and_rivets(grid, cols)
    _plinth(grid, cols)
    _cap(grid, cols)
    if cables:
        if "+X" not in connects or "-X" not in connects:
            raise ValueError("cable runs need a straight +X/-X wall")
        _cables(grid)
    return grid


def add_pipe(grid: VoxelGrid, z: int = 64) -> None:
    """A 3x3 rust pipe along the -Y face across the whole cell, with dark brackets."""
    lo_y, hi_y = -CORE - 3, -CORE - 1
    grid.fill_box((-HALF_CELL, lo_y, z), (HALF_CELL - 1, hi_y, z + 2), "rust")
    for x in (-24, 0, 24):
        grid.fill_box((x - 1, lo_y, z - 1), (x + 1, hi_y, z + 3), "hull_dark")
