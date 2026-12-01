"""Derelict bulkhead whose three cable runs have been cut; the severed ends dangle against the wall."""

from themes.retro.derelict import DERELICT_RECOLOUR, derelict_variants, recolour
from themes.retro.models.tiles._wall import CORE, build_wall
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec

INFO = AssetInfo(
    "wall_cables_torn", "derelict", "tiles", footprint_cells=(1, 1), connects=("+X", "-X")
)

# per cable key: (first x of the gap, last x of the gap, left dangle length, right dangle length)
CUTS: dict[str, tuple[int, int, int, int]] = {
    "cable_black": (-22, -12, 14, 8),
    "cable_red": (8, 18, 10, 16),
    "cable_yellow": (-9, -3, 6, 12),
}
CABLE_Y = (-CORE - 2, -CORE - 1)  # 1-2 voxels proud of the wall face, inside the 4-voxel limit
DRIFT_EVERY = 5  # a dangling end sways one voxel sideways per this many voxels of drop


def _run_z(grid: VoxelGrid, key: str, x: int) -> int:
    """The lowest z of ``key``'s cable at column ``x``."""
    zs = [z for (px, py, z), k in grid.items() if k == key and px == x and py == CABLE_Y[1]]
    if not zs:
        raise ValueError(f"wall_cables_torn: no {key} cable at x={x}")
    return min(zs)


def _cut(grid: VoxelGrid, key: str, x_lo: int, x_hi: int) -> None:
    for pos in [p for p, k in grid.items() if k == key and x_lo <= p[0] <= x_hi]:
        grid.remove(pos)


def _dangle(grid: VoxelGrid, key: str, x: int, z_top: int, length: int, drift: int) -> None:
    for i in range(length):
        dx = x + drift * (i // DRIFT_EVERY)
        grid.fill_box((dx, CABLE_Y[0], z_top - i), (dx, CABLE_Y[1], z_top - i), key)


def _tear(grid: VoxelGrid, key: str, cut: tuple[int, int, int, int]) -> None:
    x_lo, x_hi, left_len, right_len = cut
    left_z = _run_z(grid, key, x_lo - 1)
    right_z = _run_z(grid, key, x_hi + 1)
    _cut(grid, key, x_lo, x_hi)
    _dangle(grid, key, x_lo - 1, left_z, left_len, 1)
    _dangle(grid, key, x_hi + 1, right_z, right_len, -1)


def build_clean() -> VoxelGrid:
    grid = build_wall(INFO.connects, cables=True)
    for key, cut in CUTS.items():
        _tear(grid, key, cut)
    return recolour(grid, DERELICT_RECOLOUR)


def build() -> list[ModelSpec]:
    return derelict_variants(INFO, build_clean(), power_variants=False)
