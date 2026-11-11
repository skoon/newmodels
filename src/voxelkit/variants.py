"""Derived variants of a voxel grid: deterministic wear and powered-off."""

import random
from collections.abc import Mapping
from dataclasses import dataclass

from voxelkit.grid import Coord, VoxelGrid
from voxelkit.palette import PaletteEntry


@dataclass(frozen=True)
class WearRules:
    # palette key -> stain keys that may replace it
    stain_map: Mapping[str, tuple[str, ...]]
    stain_count: int
    # chance that an edge/corner voxel of a stainable key is chipped away
    chip_chance: float
    # chance that an emissive voxel is burnt out
    dead_chance: float
    # keys that may be chipped; None means every stainable key. Leave thin
    # supports (legs, posts) out so chips cannot cut them through.
    chip_keys: frozenset[str] | None = None


def _distance_sq(a: Coord, b: Coord) -> int:
    return sum((p - q) ** 2 for p, q in zip(a, b))


def apply_wear(
    grid: VoxelGrid,
    rules: WearRules,
    palette: Mapping[str, PaletteEntry],
    seed: int,
) -> VoxelGrid:
    """Return a worn copy: stain blobs, chipped edges and dead emissive voxels."""
    rng = random.Random(seed)
    worn = grid.copy()
    exposed = sorted(pos for pos, _ in grid.items() if grid.exposed_face_count(pos) > 0)
    stainable = [pos for pos in exposed if grid.get(pos) in rules.stain_map]
    if rules.stain_count > 0 and not stainable:
        raise ValueError("wear rules match no exposed voxels")

    for _ in range(rules.stain_count):
        centre = rng.choice(stainable)
        reach_sq = rng.randint(1, 2) ** 2 + 1
        pick = rng.randrange(1000)
        for pos in stainable:
            if _distance_sq(pos, centre) <= reach_sq:
                options = rules.stain_map[grid.get(pos)]
                worn.set(pos, options[pick % len(options)])

    chippable = (
        stainable
        if rules.chip_keys is None
        else [pos for pos in stainable if grid.get(pos) in rules.chip_keys]
    )
    for pos in chippable:
        if grid.exposed_face_count(pos) >= 2 and rng.random() < rules.chip_chance:
            worn.remove(pos)

    for pos in exposed:
        entry = palette[grid.get(pos)]
        if entry.emission > 0 and rng.random() < rules.dead_chance:
            worn.set(pos, entry.off_key)

    return worn


def power_off(grid: VoxelGrid, palette: Mapping[str, PaletteEntry]) -> VoxelGrid:
    """Return a copy with every emissive voxel swapped for its powered-off twin."""
    off = grid.copy()
    for pos, key in grid.items():
        entry = palette[key]
        if entry.emission > 0:
            off.set(pos, entry.off_key)
    return off
