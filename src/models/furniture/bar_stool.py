"""Bar stool: steel pedestal with a padded seat. Unpowered, so clean and worn only."""

from models.furniture.wear import furniture_variants, wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

FOOTPRINT_CELLS = (1, 1)
WEAR_RULES = wear_rules(
    {
        "seat_red": ("grime",),
        "steel": ("rust",),
        "steel_dark": ("rust",),
    },
    stain_count=3,
    chip_keys=frozenset({"seat_red"}),
)


def _clean_grid() -> VoxelGrid:
    g = VoxelGrid()
    g.fill_box((-3, -3, 0), (2, 2, 0), "steel_dark")
    g.fill_box((-1, -1, 1), (0, 0, 10), "steel")
    g.fill_box((-2, -2, 5), (1, 1, 5), "steel_dark")
    g.fill_box((-3, -3, 11), (2, 2, 11), "steel_dark")
    g.fill_box((-4, -4, 12), (3, 3, 13), "seat_red")
    return g


def _add_tape_patch(g: VoxelGrid) -> None:
    g.recolor_box((1, -4, 13), (2, 3, 13), "tape_grey")
    g.recolor_box((1, -4, 12), (2, -4, 12), "tape_grey")


def build() -> list[ModelSpec]:
    return furniture_variants("bar_stool", _clean_grid(), WEAR_RULES, _add_tape_patch)
