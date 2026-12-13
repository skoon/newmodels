"""HD Cyberpunk Vending Machine: 1 x 1 world cell (0.88 x 0.88 m, ~1.87 m tall).

Origin is the floor center of the cell; the cabinet back sits flush on +Y
(y=15) against a wall and faces -Y. Sculpted at 2x resolution (2.75 cm/voxel)
with a deep product showcase housing cylindrical cans, recessed touchscreen,
3x4 chrome keypad, angled dispense flap, marquee lightbox, and rooftop fan.
"""

from hd_models.common import hd_variants, hd_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec
from voxelkit.shapes import fill_cylinder, fill_ramp, hollow_grid

CATEGORY = "props"
FOOTPRINT_CELLS = (1, 1)

WEAR_RULES = hd_wear_rules(
    {
        "vend_body": ("rust", "grime"),
        "vend_panel": ("grime", "rust"),
        "vend_base": ("rust",),
        "steel_dark": ("rust",),
    },
    stain_count=24,
    stain_radius=(2, 3),
    chip_chance=0.025,
    dead_chance=0.14,
    chip_keys=frozenset({"vend_body", "vend_panel"}),
)

FRONT = -5
BACK = 15
SHELF_Z = (20, 29, 38, 47)
PRODUCT_KEYS = ("neon_cyan", "neon_magenta", "neon_yellow", "cap_red", "tech_white")


def _add_cabinet_and_base(g: VoxelGrid) -> None:
    # Leveling feet at four corners on z=0..1 + recessed plinth base (z=2..4)
    for x0, x1 in ((-14, -11), (10, 13)):
        for y0, y1 in ((FRONT, FRONT + 3), (BACK - 3, BACK)):
            g.fill_box((x0, y0, 0), (x1, y1, 1), "steel_dark")
    g.fill_box((-14, FRONT, 2), (13, BACK, 4), "vend_base")
    for x in range(-10, 10, 3):
        g.recolor_box((x, FRONT, 2), (x + 1, FRONT, 3), "steel_dark")

    # Main cabinet shell (z=5..65) + panel seams + side intake vents
    g.fill_box((-14, FRONT, 5), (13, BACK, 65), "vend_body")
    for z in (17, 55, 64, 65):
        g.recolor_box((-14, FRONT, z), (13, BACK, z), "vend_panel")

    for side_x in (-14, 13):
        g.recolor_box((side_x, FRONT, 5), (side_x, FRONT, 56), "bezel")
        g.recolor_box((side_x, 2, 12), (side_x, 11, 24), "steel_dark")
        for z in range(14, 23, 2):
            g.recolor_box((side_x, 3, z), (side_x, 10, z), "rack_black")
        g.recolor_box((side_x, 3, 46), (side_x, 10, 56), "vend_panel")

    # Twin vertical neon edge light bars flanking the front face
    for x in (-13, 12):
        g.recolor_box((x, FRONT, 6), (x, FRONT, 54), "neon_cyan")


def _add_marquee(g: VoxelGrid) -> None:
    # Projecting top lightbox (y=-6..-5, z=57..64)
    g.fill_box((-13, FRONT - 1, 57), (12, FRONT, 64), "bezel")
    g.recolor_box((-12, FRONT - 1, 58), (11, FRONT - 1, 63), "neon_magenta")
    # Stylized geometric glyphs carved into the glowing sign face
    # Left glyph
    g.recolor_box((-10, FRONT - 1, 59), (-9, FRONT - 1, 62), "vend_glass")
    g.recolor_box((-8, FRONT - 1, 60), (-7, FRONT - 1, 61), "vend_glass")
    g.recolor_box((-6, FRONT - 1, 59), (-5, FRONT - 1, 62), "vend_glass")
    # Center glyph
    g.recolor_box((-2, FRONT - 1, 59), (-2, FRONT - 1, 62), "vend_glass")
    g.recolor_box((0, FRONT - 1, 60), (1, FRONT - 1, 62), "vend_glass")
    g.recolor_box((2, FRONT - 1, 59), (2, FRONT - 1, 62), "vend_glass")
    # Right glyph
    g.recolor_box((5, FRONT - 1, 59), (6, FRONT - 1, 62), "vend_glass")
    g.recolor_box((7, FRONT - 1, 59), (8, FRONT - 1, 59), "vend_glass")
    g.recolor_box((9, FRONT - 1, 60), (9, FRONT - 1, 62), "vend_glass")


def _add_showcase_window(g: VoxelGrid) -> None:
    # Deep recessed showcase cavity (x=-11..2, y=-5..4, z=20..53)
    g.clear_box((-11, FRONT, 20), (2, 4, 53))
    g.recolor_box((-11, 5, 20), (2, 5, 53), "vend_glass")
    # Frame bezel surround
    g.recolor_box((-12, FRONT, 19), (3, FRONT, 54), "bezel")
    # Overhead interior display light bar
    g.fill_box((-10, -2, 53), (1, 0, 53), "neon_cyan")

    # Four stocked shelves with cylindrical cans and boxed snacks
    for s_idx, z in enumerate(SHELF_Z):
        g.fill_box((-11, -2, z), (2, 4, z), "vend_shelf")
        g.recolor_box((-11, -3, z), (2, -3, z), "chrome")
        if z >= 47:
            continue
        for slot, cx in enumerate((-9, -5, -1)):
            key = PRODUCT_KEYS[(s_idx + slot) % len(PRODUCT_KEYS)]
            if (s_idx + slot) % 2 == 0:
                fill_cylinder(g, (float(cx), 1.0), z + 1, z + 5, 1.1, key, axis="z")
                fill_cylinder(g, (float(cx), 1.0), z + 5, z + 5, 1.0, "chrome", axis="z")
            else:
                g.fill_box((cx - 1, 0, z + 1), (cx + 1, 2, z + 5), key)
                g.recolor_box((cx, 0, z + 2), (cx, 0, z + 4), "tech_white")


def _add_control_panel(g: VoxelGrid) -> None:
    g.recolor_box((4, FRONT, 18), (11, FRONT, 54), "vend_panel")
    # Recessed glowing touchscreen display
    g.clear_box((5, FRONT, 41), (10, FRONT, 50))
    g.recolor_box((5, FRONT + 1, 41), (10, FRONT + 1, 50), "vend_glass")
    g.recolor_box((6, FRONT + 1, 47), (9, FRONT + 1, 48), "neon_cyan")
    g.recolor_box((6, FRONT + 1, 44), (8, FRONT + 1, 45), "neon_magenta")
    g.recolor_box((6, FRONT + 1, 42), (9, FRONT + 1, 42), "neon_yellow")

    # Raised 3x4 chrome keypad on dark pad
    g.recolor_box((5, FRONT, 26), (10, FRONT, 38), "vend_base")
    for x in (6, 8, 10):
        for z in (28, 30, 32, 34):
            g.set((x, FRONT - 1, z), "chrome")

    # Card reader & status LEDs
    g.recolor_box((5, FRONT, 20), (10, FRONT, 24), "vend_base")
    g.set((6, FRONT, 23), "led_green")
    g.set((8, FRONT, 23), "led_amber")
    g.fill_box((6, FRONT - 1, 21), (9, FRONT - 1, 21), "chrome")


def _add_dispense_chute_and_roof(g: VoxelGrid) -> None:
    # Recessed lower dispense chute (x=-11..2, y=-5..2, z=7..16)
    g.clear_box((-11, FRONT, 7), (2, 2, 16))
    g.recolor_box((-11, 3, 6), (2, 3, 16), "vend_glass")
    g.recolor_box((-11, FRONT, 6), (2, 2, 6), "steel_dark")
    # Angled internal push-flap attached to side walls & top + chrome push bar
    fill_ramp(g, (-11, FRONT + 1, 11), (2, FRONT + 3, 16), "y", "vend_panel", ascending=True)
    g.fill_box((-11, FRONT, 11), (2, FRONT, 11), "chrome")

    # Rooftop condenser housing & fan grille (z=66..67)
    g.fill_box((-9, 2, 66), (8, 12, 67), "steel_dark")
    g.recolor_box((-6, 4, 67), (5, 10, 67), "rack_black")
    fill_cylinder(g, (-0.5, 7.0), 67, 67, 2.5, "chrome", axis="z")
    g.set((0, 7, 67), "steel_dark")


def _add_worn_detail(g: VoxelGrid) -> None:
    # Diagonal graffiti tag on the right side wall
    for step in range(10):
        g.recolor_box((13, 0 + step, 18 + step), (13, 1 + step, 20 + step), "graffiti_pink")
        g.recolor_box((13, 9 - step, 18 + step), (13, 10 - step, 20 + step), "graffiti_pink")
    # Rust streaks beneath dispense chute & taped panel repair
    g.recolor_box((-10, FRONT, 2), (-2, FRONT, 5), "rust")
    g.recolor_box((5, FRONT, 6), (10, FRONT, 14), "tape_grey")
    # Flickered-out right end of marquee light (preserving dark glyph strokes)
    for x in range(4, 12):
        for z in range(58, 64):
            if g.get((x, FRONT - 1, z)) == "neon_magenta":
                g.set((x, FRONT - 1, z), "neon_magenta_off")


def _clean_grid() -> VoxelGrid:
    g = VoxelGrid()
    _add_cabinet_and_base(g)
    _add_marquee(g)
    _add_showcase_window(g)
    _add_control_panel(g)
    _add_dispense_chute_and_roof(g)
    return hollow_grid(g, wall_thickness=2)


def build() -> list[ModelSpec]:
    return hd_variants(
        "vending_machine",
        CATEGORY,
        _clean_grid(),
        WEAR_RULES,
        add_worn_detail=_add_worn_detail,
        preview_dir=(0.75, -1.0, 0.45),
    )
