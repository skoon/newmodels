"""Small cargo crate: planked wooden box inside a raised rusty frame, cross brace and stencil."""

from themes.retro.models.props._crate import build_crate
from themes.retro.variants import retro_variants
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec

INFO = AssetInfo("crate_small", "shared", "props", footprint_cells=(1, 1))

SIZE = 24


def build_clean() -> VoxelGrid:
    return build_crate(SIZE)


def build() -> list[ModelSpec]:
    return retro_variants(INFO, build_clean(), power_variants=True)
