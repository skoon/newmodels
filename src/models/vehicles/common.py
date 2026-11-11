"""Shared vehicle shapes: wheels, wheel wells and the standard palette keys.

A vehicle body is drawn around the middle of its footprint with the nose at -Y,
so wheels sit on the x edges and the length runs along y. Each tyre becomes its
own part so an engine can spin it: the pivot is the centre of the tyre's bounds,
which is the axle.
"""

from math import isqrt

from voxelkit.grid import VoxelGrid
from voxelkit.model import Vec3

TYRE = "boot_black"
HUB = "chrome"
GLASS = "vend_glass"
HEADLIGHT = "neon_yellow"
TAILLIGHT = "laser_red"
TRIM = "chrome"
BUMPER = "chrome_dark"

WheelPart = tuple[str, VoxelGrid, Vec3]


def wheel(
    g: VoxelGrid,
    x0: int,
    axle_y: int,
    radius: int,
    width: int = 4,
    *,
    tyre: str = TYRE,
    hub: str = HUB,
) -> None:
    """A tyre drawn as a disc in the Y-Z plane and extruded `width` columns from x0."""
    x1 = x0 + width - 1
    for dz in range(-radius, radius + 1):
        half = isqrt(radius * radius - dz * dz)
        g.fill_box((x0, axle_y - half, radius + dz), (x1, axle_y + half, radius + dz), tyre)
    for face in (x0, x1):
        g.recolor_box((face, axle_y - 1, radius - 1), (face, axle_y, radius), hub)


def wheel_well(g: VoxelGrid, x0: int, x1: int, axle_y: int, radius: int,
               top_z: int, *, reach: int = 1) -> None:
    """Clear a well in the body so the tyre reads as sitting under the arch."""
    g.clear_box((x0, axle_y - radius - reach, 0), (x1, axle_y + radius + reach, top_z))


def build_wheels(
    body: VoxelGrid,
    x_ranges: tuple[tuple[int, int], ...],
    axles: tuple[int, ...],
    radius: int,
    width: int = 4,
    *,
    axle_names: tuple[str, ...] | None = None,
) -> list[WheelPart]:
    """Carve wheel wells into `body`; return (part name, tyre grid, axle pivot) each.

    A two-sided axle (two x ranges) yields `wheel_FL`/`wheel_FR`, a single-range
    one (a motorcycle) yields `wheel_F`.
    """
    labels = axle_names or tuple(str(index + 1) for index in range(len(axles)))
    for axle in axles:
        for x0, x1 in x_ranges:
            wheel_well(body, x0, x1, axle, radius, 2 * radius)

    parts: list[WheelPart] = []
    sides = ("L", "R") if len(x_ranges) == 2 else ("",)
    for axle, label in zip(axles, labels):
        for side, (x0, _) in zip(sides, x_ranges):
            tyre = VoxelGrid()
            wheel(tyre, x0, axle, radius, width)
            lo, hi = tyre.bounds()
            pivot = tuple((lo[axis] + hi[axis] + 1) / 2 for axis in range(3))
            parts.append((f"wheel_{label}{side}", tyre, pivot))
    return parts


def window_band(g: VoxelGrid, x: int, y0: int, y1: int, z0: int, z1: int,
                *, pillar_every: int = 0, pillar: str | None = None) -> None:
    """Glass along one side, optionally interrupted by body-coloured pillars."""
    g.recolor_box((x, y0, z0), (x, y1, z1), GLASS)
    if pillar_every and pillar is not None:
        for y in range(y0, y1 + 1, pillar_every):
            g.recolor_box((x, y, z0), (x, y, z1), pillar)
