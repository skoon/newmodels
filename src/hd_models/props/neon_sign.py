"""HD Wall Neon Sign: 1 x 1 world cell, wall-backed on +Y (y=15). Powered.

A projecting dark-housing shop sign with an upper rain visor, proud neon cyan
border tubing, four corner amber chase bulbs, a bold magenta X/chevron emblem
wired with black electrode standoffs, vertical steel wall conduits, and a
floor-mounted junction/transformer box resting on z=0.
"""

from hd_models.common import hd_variants, hd_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec
from voxelkit.shapes import hollow_grid

CATEGORY = "props"
FOOTPRINT_CELLS = (1, 1)

WEAR_RULES = hd_wear_rules(
    {
        "rack_black": ("grime", "rust"),
        "steel_dark": ("rust",),
        "pipe_steel": ("rust",),
    },
    stain_count=20,
    stain_radius=(2, 3),
    chip_chance=0.02,
    dead_chance=0.14,
    chip_keys=frozenset({"rack_black"}),
)

LEFT, RIGHT = -14, 13
FRONT, BACK = 10, 15
SIGN_Z = (28, 59)
GLYPH_Y = FRONT - 1


def _add_housing_and_conduit(g: VoxelGrid) -> None:
    # Floor-mounted transformer/junction box (z=0..10, flush to wall y=15)
    g.fill_box((-6, 9, 0), (5, BACK, 10), "steel_dark")
    g.recolor_box((-5, 9, 2), (4, 9, 8), "bezel")
    g.set((-2, 8, 5), "chrome")
    g.set((3, 9, 7), "led_amber")
    g.fill_box((1, 8, 4), (2, 8, 6), "cap_red")

    # Twin vertical conduit pipes + cable risers from box up into sign housing
    for cx in (-4, 2):
        g.fill_box((cx, 12, 11), (cx + 1, BACK, SIGN_Z[0] - 1), "pipe_steel")
        for cz in (15, 22):
            g.fill_box((cx - 1, 11, cz), (cx + 2, BACK, cz + 1), "chrome")
    g.fill_box((-1, 13, 11), (0, BACK, SIGN_Z[0] - 1), "cable_black")

    # Main wall sign cabinet + protective bezel rim & rain visor
    g.fill_box((LEFT, FRONT, SIGN_Z[0]), (RIGHT, BACK, SIGN_Z[1]), "rack_black")
    g.recolor_box((LEFT, FRONT, SIGN_Z[0]), (RIGHT, BACK, SIGN_Z[0] + 1), "bezel")
    g.recolor_box((LEFT, FRONT, SIGN_Z[1] - 1), (RIGHT, BACK, SIGN_Z[1]), "bezel")
    g.fill_box((LEFT, FRONT - 2, SIGN_Z[1]), (RIGHT, BACK, SIGN_Z[1] + 1), "bezel")
    for x in (LEFT, LEFT + 1, RIGHT - 1, RIGHT):
        g.recolor_box((x, FRONT, SIGN_Z[0]), (x, BACK, SIGN_Z[1]), "bezel")


def _add_neon_tubes(g: VoxelGrid) -> None:
    # Proud glowing cyan outer rectangle at y = GLYPH_Y
    g.fill_box((LEFT + 3, GLYPH_Y, SIGN_Z[0] + 3), (LEFT + 3, GLYPH_Y, SIGN_Z[1] - 3), "neon_cyan")
    g.fill_box((RIGHT - 3, GLYPH_Y, SIGN_Z[0] + 3), (RIGHT - 3, GLYPH_Y, SIGN_Z[1] - 3), "neon_cyan")
    g.fill_box((LEFT + 3, GLYPH_Y, SIGN_Z[0] + 3), (RIGHT - 3, GLYPH_Y, SIGN_Z[0] + 3), "neon_cyan")
    g.fill_box((LEFT + 3, GLYPH_Y, SIGN_Z[1] - 3), (RIGHT - 3, GLYPH_Y, SIGN_Z[1] - 3), "neon_cyan")
    # Corner mounting standoffs + amber chase lights
    for cx in (LEFT + 5, RIGHT - 5):
        for cz in (SIGN_Z[0] + 5, SIGN_Z[1] - 5):
            g.fill_box((cx, GLYPH_Y, cz), (cx + 1, GLYPH_Y, cz + 1), "led_amber")

    # Bold double-stroke magenta X / chevron emblem
    for step in range(13):
        x = -7 + step
        z1 = 36 + step
        z2 = 50 - step
        g.fill_box((x, GLYPH_Y, z1), (x, GLYPH_Y, z1 + 1), "neon_magenta")
        g.fill_box((x, GLYPH_Y, z2), (x, GLYPH_Y, z2 + 1), "neon_magenta")
    # Electrode boot caps linking tubes back to rack housing
    for ex in (-7, 5):
        for ez in (36, 50):
            g.set((ex, FRONT, ez), "cable_black")


def _add_worn_detail(g: VoxelGrid) -> None:
    # Dead upper-right chevron arm + dimmed border section
    for step in range(5, 13):
        x = -7 + step
        for z in (36 + step, 37 + step, 50 - step, 51 - step):
            if g.get((x, GLYPH_Y, z)) == "neon_magenta":
                g.set((x, GLYPH_Y, z), "neon_magenta_off")
    for x in range(2, 11):
        if g.get((x, GLYPH_Y, SIGN_Z[1] - 3)) == "neon_cyan":
            g.set((x, GLYPH_Y, SIGN_Z[1] - 3), "neon_cyan_off")
    g.recolor_box((-4, 12, 16), (-3, 14, 19), "tape_grey")
    g.recolor_box((-6, 9, 0), (5, 11, 2), "rust")
    for step in range(7):
        g.recolor_box((-5 + step, 9, 2 + step), (-5 + step, 9, 2 + step), "graffiti_pink")


def _clean_grid() -> VoxelGrid:
    g = VoxelGrid()
    _add_housing_and_conduit(g)
    _add_neon_tubes(g)
    return hollow_grid(g, wall_thickness=2)


def build() -> list[ModelSpec]:
    return hd_variants(
        "neon_sign",
        CATEGORY,
        _clean_grid(),
        WEAR_RULES,
        add_worn_detail=_add_worn_detail,
        preview_dir=(0.7, -1.0, 0.35),
    )
