"""Shared weapon pieces: the grip that sits on the hand attach point, and the variant builder.

Weapons point their barrel along -Y (the character's forward); the grip's top voxel is (0, 0, 0).
"""

from themes.retro.templates.hd_body import CHARACTER_WEAR
from themes.retro.variants import retro_variants
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import Marker, ModelSpec, Vec3


def weapon_info(weapon_id: str) -> AssetInfo:
    return AssetInfo(weapon_id, "shared", "weapons")


def add_grip(grid: VoxelGrid, *, depth: int = 5, key: str = "hull_dark") -> None:
    """A 2-wide, 3-long grip hanging below the origin, with a rubber wrap."""
    grid.fill_box((-1, -1, -depth), (0, 1, 0), key)
    grid.fill_box((-1, -1, -depth + 1), (0, 1, -2), "rubber")


def weapon_variants(info: AssetInfo, grid: VoxelGrid, muzzle: Vec3) -> list[ModelSpec]:
    return retro_variants(
        info,
        grid,
        power_variants=False,
        rules=CHARACTER_WEAR,
        markers=(Marker("muzzle", muzzle),),
    )
