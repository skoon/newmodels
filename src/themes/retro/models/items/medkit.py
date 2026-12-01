"""Medkit: a white case with red crosses on the lid and front, teal latches and a carry handle."""

from themes.retro.models.items._item import item_info, item_variants
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

INFO = item_info("medkit")


def _cross(grid: VoxelGrid, lo: tuple[int, int, int], hi: tuple[int, int, int]) -> None:
    grid.recolor_box(lo, hi, "medical_red")


def build_clean() -> VoxelGrid:
    g = VoxelGrid()
    g.fill_box((-7, -5, 0), (6, 4, 5), "suit_white")
    g.fill_box((-7, -5, 3), (6, 4, 3), "suit_teal")  # lid seam
    for face_y in (-5, 4):  # crosses on the front and back; the lid carries the handle
        _cross(g, (-1, face_y, 0), (0, face_y, 2))
        _cross(g, (-2, face_y, 1), (1, face_y, 1))
    for x in (-5, 4):
        g.set((x, -6, 3), "steel")
    g.fill_box((-3, -1, 6), (-3, 0, 7), "hull_dark")
    g.fill_box((2, -1, 6), (2, 0, 7), "hull_dark")
    g.fill_box((-3, -1, 7), (2, 0, 7), "hull_dark")
    return g


def build() -> list[ModelSpec]:
    return item_variants(INFO, build_clean())
