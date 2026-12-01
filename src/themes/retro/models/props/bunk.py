"""Bunk: a two-tier crew bunk along x, steel posts, white mattresses with teal blankets and a front ladder."""

from themes.retro.variants import retro_variants
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec

INFO = AssetInfo("bunk", "station", "props", footprint_cells=(1, 1))
LO_X, HI_X = -30, 29
LO_Y, HI_Y = -14, 13
TOP = 56
DECKS = (8, 38)  # bottom of each bed platform


def _bed(g: VoxelGrid, z0: int) -> None:
    g.fill_box((LO_X + 2, LO_Y + 1, z0), (HI_X - 2, HI_Y - 1, z0 + 2), "hull_dark")
    g.fill_box((LO_X + 2, LO_Y + 2, z0 + 3), (HI_X - 2, HI_Y - 2, z0 + 6), "suit_white")
    g.fill_box((-8, LO_Y + 2, z0 + 7), (HI_X - 2, HI_Y - 2, z0 + 7), "suit_teal")  # blanket
    g.fill_box((-8, LO_Y + 1, z0 + 3), (HI_X - 2, LO_Y + 1, z0 + 7), "suit_teal")  # blanket over the front edge
    g.fill_box((LO_X + 3, -6, z0 + 7), (LO_X + 9, 5, z0 + 8), "suit_white")  # pillow


def build_clean() -> VoxelGrid:
    g = VoxelGrid()
    for x in (LO_X, HI_X - 1):
        for y in (LO_Y, HI_Y - 1):
            g.fill_box((x, y, 0), (x + 1, y + 1, TOP), "steel_dark")
    for z0 in DECKS:
        _bed(g, z0)
    g.fill_box((LO_X + 2, LO_Y, DECKS[1] + 9), (HI_X - 2, LO_Y, DECKS[1] + 10), "steel_dark")  # upper guard rail
    for x in (18, 23):  # ladder rails in front of the blankets
        g.fill_box((x, LO_Y - 1, 0), (x, LO_Y - 1, DECKS[1] + 8), "steel")
    for z in range(6, DECKS[1] + 8, 6):
        g.fill_box((19, LO_Y - 1, z), (22, LO_Y - 1, z), "steel")
    return g


def build() -> list[ModelSpec]:
    return retro_variants(INFO, build_clean(), power_variants=False)
