"""Shared floor pipe-run geometry: three pipes, hazard bands, brackets and an elbow that tiles.

Pipe positions are given as ``(c, zc, r, key)``: centre ``c`` across the run, height ``zc``.
A straight run along X places a pipe at ``y = c``; the elbow's Y leg places it at ``x = c``,
so the elbow's +Y edge matches a straight run rotated to run along Y.
"""

from math import sqrt

from themes.retro import details
from voxelkit.grid import VoxelGrid
from voxelkit.shapes import fill_cylinder

PIPES: tuple[tuple[int, int, int, str], ...] = (
    (-8, 10, 4, "rust"),  # main line, z 6..14
    (4, 9, 3, "hull"),  # z 6..12
    (-8, 18, 3, "steel"),  # rides on the main line, z 15..21
)
BAND_EVERY = 16
BAND_WIDTH = 3
BRACKET_SPAN = (-13, 9)  # across the run
ELBOW_CENTRE = 16  # the elbow arcs about (16, 16)


def _band(grid: VoxelGrid, lo: tuple[int, int, int], hi: tuple[int, int, int]) -> None:
    details.hazard_stripes(grid, lo, hi, period=4)


def straight_pipes(grid: VoxelGrid, a0: int, a1: int, *, along: str) -> None:
    """Pipes from ``a0`` to ``a1`` along ``along`` ('x' or 'y'), with hazard bands every 16."""
    for c, zc, r, key in PIPES:
        fill_cylinder(grid, (c, zc), a0, a1, r, key, axis=along)
    for a in range(a0, a1 + 1):
        if a % BAND_EVERY == 0 and a + BAND_WIDTH - 1 <= a1:
            for c, zc, r, _ in PIPES:
                if along == "x":
                    _band(grid, (a, c - r, zc - r), (a + BAND_WIDTH - 1, c + r, zc + r))
                else:
                    _band(grid, (c - r, a, zc - r), (c + r, a + BAND_WIDTH - 1, zc + r))


def bracket(grid: VoxelGrid, a: int, *, along: str) -> None:
    """A floor stand and clamp rings across the run at position ``a``."""
    b0, b1 = BRACKET_SPAN
    if along == "x":
        grid.fill_box((a - 1, b0, 0), (a + 1, b1, 5), "hull_dark")
    else:
        grid.fill_box((b0, a - 1, 0), (b1, a + 1, 5), "hull_dark")
    for c, zc, r, _ in PIPES:
        fill_cylinder(grid, (c, zc), a, a, r + 1, "hull_dark", axis=along)


def elbow_pipes(grid: VoxelGrid) -> None:
    """Quarter-torus bends joining an X leg (y = c) to a Y leg (x = c) about the elbow centre."""
    k = ELBOW_CENTRE
    for c, zc, r, key in PIPES:
        bend = k - c
        for x in range(k - bend - r - 1, k):
            for y in range(k - bend - r - 1, k):
                ring = sqrt((x - k) ** 2 + (y - k) ** 2) - bend
                for z in range(zc - r, zc + r + 1):
                    if ring * ring + (z - zc) ** 2 <= r * r + 1e-9:
                        grid.set((x, y, z), key)
