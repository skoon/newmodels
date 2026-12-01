"""Wrecked security bot: torso, severed head with dead eyes and scattered limbs, wires trailing."""

from themes.retro.derelict import derelict_variants
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec

INFO = AssetInfo("bot_carcass", "derelict", "props", footprint_cells=(1, 1))


def _torso(grid: VoxelGrid) -> None:
    grid.fill_box((-12, -9, 0), (7, 8, 11), "dhull")
    grid.fill_box((-12, -9, 10), (7, 8, 11), "hull_dark")
    for z in (4, 6, 8):  # chest grille showing through the torn plating
        grid.fill_box((-9, -9, z), (4, -9, z), "rust_dark")
    grid.fill_box((-6, 2, 11), (3, 7, 14), "hull_dark")  # power pack half out


def _head(grid: VoxelGrid) -> None:
    """The visor-head lying on its side, both yellow eyes dark."""
    grid.fill_box((14, -6, 0), (25, 5, 11), "dhull")
    grid.fill_box((14, -6, 0), (25, 5, 1), "hull_dark")
    grid.fill_box((13, -5, 5), (13, 4, 7), "bezel")
    grid.fill_box((13, -3, 6), (13, -1, 6), "eye_yellow_off")
    grid.fill_box((13, 1, 6), (13, 3, 6), "eye_yellow_off")
    grid.fill_box((24, 3, 12), (24, 3, 20), "steel")  # bent antenna


def _limbs(grid: VoxelGrid) -> None:
    grid.fill_box((-28, 8, 0), (-14, 12, 4), "dhull")  # arm
    grid.fill_box((-30, 9, 0), (-29, 11, 3), "bezel")  # hand
    grid.fill_box((-24, -16, 0), (-12, -11, 5), "hull_dark")  # leg
    grid.fill_box((-10, -18, 0), (-2, -11, 3), "rust_dark")  # foot, rusted through


def _wires(grid: VoxelGrid) -> None:
    for x, y, top, key in ((-10, 4, 20, "cable_red"), (-8, 6, 17, "cable_black"), (6, 0, 21, "cable_yellow")):
        grid.fill_box((x, y, 11), (x, y, top), key)
        grid.set((x + 1, y, top), key)


def build_clean() -> VoxelGrid:
    grid = VoxelGrid()
    _torso(grid)
    _head(grid)
    _limbs(grid)
    _wires(grid)
    return grid


def build() -> list[ModelSpec]:
    return derelict_variants(INFO, build_clean(), power_variants=False)
