"""HD Corner Shower Stall: 1 x 1 world cell, wall-backed on +Y (y=15). Unpowered.

Raised non-slip shower tray with curb and chrome floor drain, full-height tiled
back wall, twin chrome-framed glass side partitions connected forward to support
a steel curtain rod, pleated vinyl shower curtain bunched left, rainfall shower
column with mixer dials, and wall soap caddy.
"""

from hd_models.common import hd_variants, hd_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

CATEGORY = "props"
FOOTPRINT_CELLS = (1, 1)

WEAR_RULES = hd_wear_rules(
    {
        "tech_white": ("grime", "tech_grey"),
        "tech_grey": ("grime", "rust"),
        "pipe_steel": ("rust",),
        "chrome": ("rust",),
    },
    stain_count=24,
    stain_radius=(2, 3),
    chip_chance=0.02,
    chip_keys=frozenset({"tech_white"}),
)

LEFT, RIGHT = -15, 14
FRONT, BACK = -14, 15
TRAY_Z = 4
CURB_Z = 6
GLASS_TOP_Z = 56
TILE_TOP_Z = 60


def _add_tray_and_wall(g: VoxelGrid) -> None:
    # Raised acrylic tray base + front/side perimeter curb + floor drain
    g.fill_box((LEFT, FRONT, 0), (RIGHT, BACK - 2, TRAY_Z), "tech_white")
    g.fill_box((LEFT, FRONT, TRAY_Z + 1), (RIGHT, FRONT + 1, CURB_Z), "tech_white")
    g.fill_box((LEFT, FRONT, TRAY_Z + 1), (LEFT + 1, BACK - 2, CURB_Z), "tech_white")
    g.fill_box((RIGHT - 1, FRONT, TRAY_Z + 1), (RIGHT, BACK - 2, CURB_Z), "tech_white")
    g.recolor_box((LEFT + 2, FRONT + 2, TRAY_Z), (RIGHT - 2, BACK - 2, TRAY_Z), "tech_grey")
    g.recolor_box((-2, -4, TRAY_Z), (1, -1, TRAY_Z), "steel_dark")
    g.recolor_box((-1, -3, TRAY_Z), (0, -2, TRAY_Z), "chrome")

    # Full-height tiled back wall on y=14..15 (large tiles for clean greedy merging)
    g.fill_box((LEFT, BACK - 1, 0), (RIGHT, BACK, TILE_TOP_Z), "tech_grey")
    for x in (-5, 4):
        g.recolor_box((x, BACK - 1, CURB_Z + 1), (x, BACK - 1, TILE_TOP_Z), "bezel")
    for z in (22, 40):
        g.recolor_box((LEFT, BACK - 1, z), (RIGHT, BACK - 1, z), "bezel")


def _add_glass_and_curtain(g: VoxelGrid) -> None:
    # Chrome-framed glass side screens covering back half (y=-2..13)
    for x in (LEFT, RIGHT):
        g.fill_box((x, -2, CURB_Z + 1), (x, BACK - 2, GLASS_TOP_Z), "vend_glass")
        g.fill_box((x, -2, CURB_Z + 1), (x, -2, GLASS_TOP_Z), "chrome")
        g.fill_box((x, BACK - 2, CURB_Z + 1), (x, BACK - 2, GLASS_TOP_Z), "chrome")
        # Top chrome side rail extending all the way forward to support the front curtain rod
        g.fill_box((x, FRONT, GLASS_TOP_Z + 1), (x, BACK - 2, GLASS_TOP_Z + 2), "chrome")

    # Front steel shower curtain rod & pleated bunched curtain on left (z=10..56)
    g.fill_box((LEFT, FRONT, GLASS_TOP_Z + 1), (RIGHT, FRONT, GLASS_TOP_Z + 2), "pipe_steel")
    g.fill_box((LEFT + 1, FRONT, 10), (-3, FRONT + 1, GLASS_TOP_Z), "tape_grey")
    for px in range(LEFT + 3, -3, 4):
        g.recolor_box((px, FRONT, 10), (px + 1, FRONT, GLASS_TOP_Z), "tech_grey")
        g.set((px, FRONT, GLASS_TOP_Z + 2), "chrome")


def _add_fittings(g: VoxelGrid) -> None:
    # Exposed chrome shower riser, rainfall head, mixer controls & soap caddy
    g.fill_box((-1, 12, 28), (0, BACK - 2, 50), "chrome")
    g.fill_box((-1, 5, 49), (0, 12, 50), "chrome")
    g.fill_box((-3, 4, 47), (2, 8, 48), "chrome")
    g.recolor_box((-2, 5, 47), (1, 7, 47), "steel_dark")
    # Mixer valve plate & twin temperature dials
    g.fill_box((-4, 12, 27), (3, BACK - 2, 31), "chrome")
    g.fill_box((-7, 12, 28), (-6, BACK - 2, 29), "chrome")
    g.fill_box((5, 12, 28), (6, BACK - 2, 29), "chrome")
    # Corner soap caddy & shampoo bottles
    g.fill_box((-11, 9, 23), (-2, BACK - 2, 24), "bezel")
    g.fill_box((-9, 10, 25), (-8, 11, 29), "seat_red")
    g.fill_box((-6, 10, 25), (-5, 11, 28), "tech_white")
    g.fill_box((-3, 10, 25), (-2, 11, 27), "shirt_orange")


def _add_worn_detail(g: VoxelGrid) -> None:
    # Dirty floor drain puddle, rust, cracked left glass + tape patch, frayed curtain
    g.recolor_box((LEFT + 3, FRONT + 3, TRAY_Z), (RIGHT - 3, 2, TRAY_Z), "grime")
    g.recolor_box((-2, -4, TRAY_Z), (1, -1, TRAY_Z), "rust")
    g.clear_box((LEFT, 1, 22), (LEFT, 4, 30))
    g.recolor_box((LEFT, -1, 25), (LEFT, 6, 27), "tape_grey")
    g.clear_box((LEFT + 2, FRONT, 10), (-6, FRONT + 1, 12))
    for step in range(6):
        g.recolor_box((-10 + step, FRONT, 1 + (step % 4)), (-9 + step, FRONT, 2 + (step % 4)), "graffiti_pink")


def _clean_grid() -> VoxelGrid:
    g = VoxelGrid()
    _add_tray_and_wall(g)
    _add_glass_and_curtain(g)
    _add_fittings(g)
    return g


def build() -> list[ModelSpec]:
    return hd_variants(
        "shower_stall",
        CATEGORY,
        _clean_grid(),
        WEAR_RULES,
        add_worn_detail=_add_worn_detail,
        preview_dir=(0.8, -1.0, 0.45),
    )
