"""Floor vent: a 40x40 slatted grate in a dark frame over a black subfloor, with a red status pip."""

from themes.retro.variants import retro_variants
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec

INFO = AssetInfo("floor_vent", "station", "props", footprint_cells=(1, 1))

LO, HI = -20, 19
FRAME = 3


def build_clean() -> VoxelGrid:
    grid = VoxelGrid()
    grid.fill_box((LO, LO, 0), (HI, HI, 1), "hull_dark")
    inner_lo, inner_hi = LO + FRAME, HI - FRAME
    grid.fill_box((inner_lo, inner_lo, 0), (inner_hi, inner_hi, 0), "subfloor")
    grid.clear_box((inner_lo, inner_lo, 1), (inner_hi, inner_hi, 1))
    for y in range(inner_lo, inner_hi + 1, 3):
        grid.fill_box((inner_lo, y, 1), (inner_hi, min(y + 1, inner_hi), 1), "grate")
    grid.set((HI - 1, LO + 1, 1), "led_red")
    return grid


def build() -> list[ModelSpec]:
    return retro_variants(INFO, build_clean(), power_variants=True)
