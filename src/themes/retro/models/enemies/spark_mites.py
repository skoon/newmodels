"""Spark mites (derelict): a swarm of eight glowing 4-voxel cubes drifting around one point; the rig animates each."""

from dataclasses import replace

from themes.retro.palette import PALETTE
from themes.retro.templates.hd_body import CHARACTER_WEAR
from themes.retro.variants import retro_variants
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo, LightSpec
from voxelkit.model import Marker, ModelSpec, Vec3

INFO = AssetInfo(
    "spark_mites",
    "derelict",
    "enemies",
    footprint_cells=(1, 1),
    rig="swarm",
    lights=(LightSpec("light_swarm", PALETTE["mite_glow"].hex, 1.0, 2.0),),
)

# glowing mites do not weather: nothing is stained, chipped or burnt out
NO_WEAR = replace(CHARACTER_WEAR, stain_count=0, chip_chance=0.0)

CENTRE = (0, 0, 32)
RADIUS = 16  # every mite's centre lies within this distance of CENTRE
SIZE = 4
# each mite's centre as an offset from CENTRE, spread so no two cubes touch
OFFSETS: tuple[tuple[int, int, int], ...] = (
    (-10, -6, 4),
    (9, -8, -5),
    (2, 10, 8),
    (-8, 8, -9),
    (0, -13, -1),
    (12, 6, 2),
    (-13, 0, -4),
    (4, 0, 12),
)


def _mite_centre(offset: tuple[int, int, int]) -> Vec3:
    return tuple(float(CENTRE[i] + offset[i]) for i in range(3))


def _mite(centre: Vec3) -> VoxelGrid:
    half = SIZE // 2
    lo = tuple(int(c) - half for c in centre)
    g = VoxelGrid()
    g.fill_box(lo, tuple(c + SIZE - 1 for c in lo), "mite_glow")
    return g


def build_parts() -> dict[str, VoxelGrid]:
    return {f"mite_{i}": _mite(_mite_centre(offset)) for i, offset in enumerate(OFFSETS)}


def build() -> list[ModelSpec]:
    names = [f"mite_{i}" for i in range(len(OFFSETS))]
    for offset in OFFSETS:
        if sum(c * c for c in offset) > RADIUS**2:
            raise ValueError(f"spark_mites: offset {offset} is outside the swarm radius {RADIUS}")
    pivots = {name: _mite_centre(offset) for name, offset in zip(names, OFFSETS)}
    parents: dict[str, str | None] = {name: None for name in names}
    light = Marker("light_swarm", tuple(float(c) for c in CENTRE), parent="mite_0")
    return retro_variants(
        INFO,
        build_parts(),
        power_variants=False,
        rules=NO_WEAR,
        pivots=pivots,
        parents=parents,
        markers=(light,),
    )
