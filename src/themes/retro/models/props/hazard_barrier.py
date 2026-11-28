"""Hazard barrier: a yellow/black striped beam on two posts with weighted feet, a cell wide."""

from themes.retro import details
from themes.retro.variants import retro_variants
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec

INFO = AssetInfo("hazard_barrier", "station", "props", footprint_cells=(1, 1))
BEAM_Z = (16, 27)


def build_clean() -> VoxelGrid:
    g = VoxelGrid()
    for x0 in (-26, 21):
        g.fill_box((x0, -6, 0), (x0 + 4, 5, 3), "hull_dark")
        g.fill_box((x0 + 1, -1, 4), (x0 + 3, 1, BEAM_Z[0] - 1), "steel_dark")
    g.fill_box((-28, -2, BEAM_Z[0]), (27, 1, BEAM_Z[1]), "hull")
    details.hazard_stripes(g, (-28, -2, BEAM_Z[0]), (27, 1, BEAM_Z[1]), period=8)
    for x in (-28, 27):  # red end caps
        g.recolor_box((x, -2, BEAM_Z[1] - 2), (x, 1, BEAM_Z[1]), "medical_red")
    return g


def build() -> list[ModelSpec]:
    return retro_variants(INFO, build_clean(), power_variants=False)
