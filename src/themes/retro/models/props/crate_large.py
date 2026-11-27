"""Large cargo crate: the small crate scaled to 44 voxels, with steel corner caps and a hazard code."""

from themes.retro.models.props._crate import build_crate
from themes.retro.variants import retro_variants
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec

INFO = AssetInfo("crate_large", "shared", "props", footprint_cells=(1, 1))

SIZE = 44
CAP = 6
LO, HI, TOP = -(SIZE // 2), SIZE // 2 - 1, SIZE - 1


def _corner_caps(grid: VoxelGrid) -> None:
    """Dark caps on all eight corners, one voxel proud on x and y."""
    for x0, x1 in ((LO - 1, LO + CAP - 1), (HI - CAP + 1, HI + 1)):
        for y0, y1 in ((LO - 1, LO + CAP - 1), (HI - CAP + 1, HI + 1)):
            for z0, z1 in ((0, CAP - 1), (TOP - CAP + 1, TOP)):
                grid.fill_box((x0, y0, z0), (x1, y1, z1), "hull_dark")


def _side_code(grid: VoxelGrid) -> None:
    """A stencilled hazard-yellow cargo code on both x faces: three blocky bars and a dot."""
    for face_x in (LO, HI):
        grid.fill_box((face_x, -12, 12), (face_x, 11, 21), "hull_dark")
        for y0 in (-9, -3, 3):
            grid.fill_box((face_x, y0, 14), (face_x, y0 + 3, 19), "hazard_yellow")
        grid.fill_box((face_x, 8, 14), (face_x, 9, 15), "hazard_yellow")


def build_clean() -> VoxelGrid:
    grid = build_crate(SIZE)
    _side_code(grid)
    _corner_caps(grid)
    return grid


def build() -> list[ModelSpec]:
    return retro_variants(INFO, build_clean(), power_variants=True)
