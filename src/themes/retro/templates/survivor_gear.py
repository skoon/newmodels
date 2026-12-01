"""Shared gear helpers for derelict survivors: ragged suits, cracked dome helmets and handheld lanterns."""

from themes.retro.templates.hd_body import DOME_RADIUS, _dome_distance
from voxelkit.grid import Coord, VoxelGrid
from voxelkit.manifest import LightSpec
from voxelkit.model import Marker

LANTERN_LIGHT = LightSpec("light_lantern", "#ffc46b", 1.0, 3.0)
LANTERN_MARKER = Marker("light_lantern", (13.0, -5.0, 27.0), parent="forearm_l")


def tear_suit(
    name: str,
    body: dict[str, VoxelGrid],
    patches: tuple[tuple[str, Coord, Coord], ...],
) -> None:
    """Recolour existing voxels inside each ``(part_name, lo, hi)`` patch to ``suit_dark``."""
    for part_name, lo, hi in patches:
        grid = body[part_name]
        touched = 0
        for x in range(lo[0], hi[0] + 1):
            for y in range(lo[1], hi[1] + 1):
                for z in range(lo[2], hi[2] + 1):
                    if (x, y, z) in grid:
                        grid.set((x, y, z), "suit_dark")
                        touched += 1
        if touched == 0:
            raise ValueError(f"{name}: tear patch on {part_name!r} ({lo}..{hi}) matched no voxels")


def crack_dome(name: str, head: VoxelGrid, dome_key: str) -> None:
    """Carve a jagged ``bezel`` crack line across the outer surface of ``dome_key``."""
    if dome_key not in head.keys_used():
        raise ValueError(f"{name}: head has no {dome_key!r} voxels to crack")
    for (x, y, z), key in list(head.items()):
        if key != dome_key or y > 1:
            continue
        if not (DOME_RADIUS - 1.5 <= _dome_distance(x, y, z) <= DOME_RADIUS):
            continue
        target_z = 62 + round(0.35 * x) + (1 if x % 3 == 0 else 0)
        if abs(z - target_z) <= 1:
            head.set((x, y, z), "bezel")


def add_lantern(forearm_l: VoxelGrid) -> Marker:
    """Attach a caged amber lantern to the front of ``forearm_l`` and return its light marker."""
    forearm_l.fill_box((11, -7, 29), (14, -4, 30), "bezel")
    forearm_l.fill_box((11, -7, 24), (14, -4, 24), "bezel")
    forearm_l.fill_box((11, -7, 25), (14, -4, 28), "dome_amber")
    for x in (11, 14):
        forearm_l.fill_box((x, -7, 25), (x, -7, 28), "hull_dark")
    return LANTERN_MARKER
