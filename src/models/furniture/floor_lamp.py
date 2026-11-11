"""Street-side floor lamp with a neon core under a clamp shade. Powered."""

from models.furniture.wear import furniture_variants, wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

FOOTPRINT_CELLS = (1, 1)
POLE_Z = 24
SHADE_Z = (24, 28)
WEAR_RULES = wear_rules(
    {
        "pipe_steel": ("rust",),
        "chrome_dark": ("rust",),
        "steel_dark": ("rust", "grime"),
    },
    stain_count=8,
    chip_keys=frozenset({"steel_dark"}),
)


def _add_stand(g: VoxelGrid) -> None:
    g.fill_box((-4, -4, 0), (3, 3, 1), "chrome_dark")
    g.recolor_box((-4, -4, 0), (3, 3, 0), "steel_dark")
    g.fill_box((-1, -1, 2), (0, 0, POLE_Z), "pipe_steel")
    for z in (8, 16):
        g.recolor_box((-1, -1, z), (0, 0, z), "chrome")
    g.fill_box((1, 1, 0), (2, 2, 0), "cable_black")


def _add_shade(g: VoxelGrid) -> None:
    # stepped flare, widest at the bottom so the core lights the floor
    g.fill_box((-3, -3, SHADE_Z[1] - 1), (2, 2, SHADE_Z[1]), "steel_dark")
    g.fill_box((-4, -4, SHADE_Z[1] - 2), (3, 3, SHADE_Z[1] - 2), "steel_dark")
    g.fill_box((-5, -5, SHADE_Z[0]), (4, 4, SHADE_Z[1] - 3), "steel_dark")
    g.recolor_box((-5, -5, SHADE_Z[0]), (-5, 4, SHADE_Z[0]), "neon_cyan")
    g.recolor_box((4, -5, SHADE_Z[0]), (4, 4, SHADE_Z[0]), "neon_cyan")
    g.recolor_box((-5, -5, SHADE_Z[0]), (4, -5, SHADE_Z[0]), "neon_cyan")
    g.recolor_box((-5, 4, SHADE_Z[0]), (4, 4, SHADE_Z[0]), "neon_cyan")
    g.recolor_box((-5, -5, SHADE_Z[1]), (4, 4, SHADE_Z[1]), "bezel")


def _add_worn_detail(g: VoxelGrid) -> None:
    g.recolor_box((-1, -1, 4), (0, 0, 12), "rust")
    g.recolor_box((-4, -1, 26), (-3, 1, 26), "tape_grey")
    g.recolor_box((-4, 3, 0), (-2, 3, 0), "grime")
    g.clear_box((3, 3, SHADE_Z[0] + 1), (4, 4, SHADE_Z[0] + 1))
    for step in range(4):
        g.recolor_box((-3 + step, -1, 18 + step), (-3 + step, -1, 18 + step),
                      "graffiti_pink")


def _clean_grid() -> VoxelGrid:
    g = VoxelGrid()
    _add_stand(g)
    _add_shade(g)
    return g


def build() -> list[ModelSpec]:
    return furniture_variants("floor_lamp", _clean_grid(), WEAR_RULES, _add_worn_detail)
