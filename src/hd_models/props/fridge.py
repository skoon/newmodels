"""HD Display Fridge: 1 x 1 world cell (0.88 x 0.88 m, ~1.79 m tall), wall-backed on +Y (y=15).

Powered commercial cooler with louvered compressor grille, recessed dual-pane
cold showcase stocked with 3D cylindrical drinks on 4 chrome-trimmed shelves,
vertical center mullion, interior cyan cooler glow, projecting chrome handle,
and top illuminated brand lightbox.
"""

from hd_models.common import hd_variants, hd_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec
from voxelkit.shapes import fill_cylinder, hollow_grid

CATEGORY = "props"
FOOTPRINT_CELLS = (1, 1)

WEAR_RULES = hd_wear_rules(
    {
        "tech_grey": ("rust", "grime"),
        "steel_dark": ("rust",),
        "vend_base": ("rust",),
    },
    stain_count=24,
    stain_radius=(2, 3),
    chip_chance=0.02,
    dead_chance=0.14,
    chip_keys=frozenset({"tech_grey"}),
)

LEFT, RIGHT = -14, 13
FRONT, BACK = -12, 15
WINDOW_Z = (14, 54)
SHELF_ZS = (16, 26, 36, 46)
PRODUCT_KEYS = ("neon_cyan", "led_green", "neon_magenta", "tech_white", "cap_red")


def _add_shell(g: VoxelGrid) -> None:
    # Corner leveling feet + insulated main cooler cabinet (expose tech_grey on flanks)
    for x0 in (LEFT, RIGHT - 2):
        for y0 in (FRONT, BACK - 2):
            g.fill_box((x0, y0, 0), (x0 + 2, y0 + 2, 1), "vend_base")
    g.fill_box((LEFT, FRONT, 2), (RIGHT, BACK, 64), "tech_grey")

    # Dark structural front frame & lower louvered compressor grille (z=2..12)
    g.recolor_box((LEFT, FRONT, 2), (RIGHT, FRONT, 12), "vend_base")
    for z in (4, 6, 8, 10):
        g.clear_box((LEFT + 3, FRONT, z), (RIGHT - 3, FRONT, z))
        g.recolor_box((LEFT + 3, FRONT + 1, z), (RIGHT - 3, FRONT + 1, z), "rack_black")
    for x in (LEFT, RIGHT):
        g.recolor_box((x, FRONT, 2), (x, FRONT + 1, 64), "steel_dark")
    g.recolor_box((LEFT, FRONT, 63), (RIGHT, BACK, 64), "steel_dark")
    # Wall-edge safety bezel strip on back top/sides so y=15 survives any chip
    g.recolor_box((LEFT, BACK, 62), (RIGHT, BACK, 64), "bezel")


def _add_showcase(g: VoxelGrid) -> None:
    # Twin recessed glass door panes divided by center mullion (x=-2..0)
    g.clear_box((LEFT + 3, FRONT, WINDOW_Z[0]), (-3, 5, WINDOW_Z[1]))
    g.clear_box((1, FRONT, WINDOW_Z[0]), (RIGHT - 4, 5, WINDOW_Z[1]))
    # Clear behind mullion inside cavity so shelves/drinks sit continuously inside
    g.clear_box((-2, FRONT + 2, WINDOW_Z[0]), (0, 5, WINDOW_Z[1]))
    g.recolor_box((LEFT + 3, 6, WINDOW_Z[0]), (RIGHT - 4, 6, WINDOW_Z[1]), "vend_glass")
    g.recolor_box((LEFT + 2, FRONT, WINDOW_Z[0] - 1), (RIGHT - 3, FRONT, WINDOW_Z[1] + 1), "bezel")
    # Interior side cooler LEDs
    g.fill_box((LEFT + 3, FRONT + 3, WINDOW_Z[0]), (LEFT + 3, FRONT + 3, WINDOW_Z[1]), "neon_cyan")
    g.fill_box((RIGHT - 4, FRONT + 3, WINDOW_Z[0]), (RIGHT - 4, FRONT + 3, WINDOW_Z[1]), "neon_cyan")

    # 4 chrome-trimmed shelves with 3D cylindrical drinks
    for s_idx, z in enumerate(SHELF_ZS):
        g.fill_box((LEFT + 3, FRONT + 2, z), (RIGHT - 4, 5, z), "vend_shelf")
        g.recolor_box((LEFT + 3, FRONT + 2, z), (RIGHT - 4, FRONT + 2, z), "chrome")
        if z >= 46:
            continue
        for slot, cx in enumerate((-9, -4, 3, 7)):
            key = PRODUCT_KEYS[(s_idx + slot) % len(PRODUCT_KEYS)]
            fill_cylinder(g, (float(cx), -4.0), z + 1, z + 5, 1.1, key, axis="z")
            fill_cylinder(g, (float(cx), -4.0), z + 6, z + 6, 0.9, "chrome", axis="z")


def _add_door_and_header(g: VoxelGrid) -> None:
    # Left chrome door hinges + projecting right vertical grab handle
    for hz in (15, 34, 53):
        g.fill_box((LEFT + 1, FRONT - 1, hz), (LEFT + 2, FRONT, hz + 1), "chrome")
    g.fill_box((RIGHT - 2, FRONT - 2, 24), (RIGHT - 2, FRONT - 2, 46), "chrome")
    for pz in (24, 46):
        g.fill_box((RIGHT - 2, FRONT - 1, pz), (RIGHT - 2, FRONT, pz), "chrome")

    # Top illuminated brand header lightbox (z=56..62)
    g.recolor_box((LEFT + 3, FRONT, 56), (RIGHT - 3, FRONT, 62), "bezel")
    g.recolor_box((LEFT + 4, FRONT, 58), (2, FRONT, 60), "neon_cyan")
    g.recolor_box((4, FRONT, 58), (RIGHT - 5, FRONT, 60), "led_green")


def _add_worn_detail(g: VoxelGrid) -> None:
    # Rust along bottom compressor grille & door seal, taped hinge, pink side X-tag
    g.recolor_box((LEFT + 3, FRONT + 1, 4), (RIGHT - 3, FRONT + 1, 10), "rust")
    g.recolor_box((LEFT + 1, FRONT, 15), (LEFT + 2, FRONT, 21), "tape_grey")
    for step in range(10):
        g.recolor_box((RIGHT, -4 + step, 18 + step), (RIGHT, -3 + step, 20 + step), "graffiti_pink")
        g.recolor_box((RIGHT, 5 - step, 18 + step), (RIGHT, 6 - step, 20 + step), "graffiti_pink")
    g.recolor_box((-8, FRONT, 2), (2, FRONT, 3), "grime")
    for z in range(30, 50):
        if g.get((RIGHT - 4, FRONT + 3, z)) == "neon_cyan":
            g.set((RIGHT - 4, FRONT + 3, z), "neon_cyan_off")


def _clean_grid() -> VoxelGrid:
    g = VoxelGrid()
    _add_shell(g)
    _add_showcase(g)
    _add_door_and_header(g)
    return hollow_grid(g, wall_thickness=2)


def build() -> list[ModelSpec]:
    return hd_variants(
        "fridge",
        CATEGORY,
        _clean_grid(),
        WEAR_RULES,
        add_worn_detail=_add_worn_detail,
        preview_dir=(0.75, -1.0, 0.45),
    )
