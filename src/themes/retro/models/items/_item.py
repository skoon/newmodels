"""Shared item helpers: info and the variant builder. Items sit on z = 0, centred on x/y."""

from themes.retro.templates.hd_body import CHARACTER_WEAR
from themes.retro.variants import retro_variants
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec


def item_info(item_id: str) -> AssetInfo:
    return AssetInfo(item_id, "shared", "items")


def item_variants(info: AssetInfo, grid: VoxelGrid) -> list[ModelSpec]:
    return retro_variants(info, grid, power_variants=False, rules=CHARACTER_WEAR)
