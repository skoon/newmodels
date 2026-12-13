"""HD Street Terminal: 1 x 1 world cell (0.88 x 0.88 m, ~1.76 m tall).

Freestanding public info/net kiosk terminal facing -Y with a bolted baseplate,
chamfered column with rear power conduit, hooded visor housing a deep
recessed glowing CRT/UI screen, angled tactile keypad console, and rooftop
transceiver whip antenna.
"""

from hd_models.common import hd_variants, hd_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec
from voxelkit.shapes import hollow_grid

CATEGORY = "props"
FOOTPRINT_CELLS = (1, 1)

WEAR_RULES = hd_wear_rules(
    {
        "vend_body": ("rust", "grime"),
        "vend_panel": ("grime", "rust"),
        "vend_base": ("rust",),
        "post_grey": ("rust", "grime"),
        "steel_dark": ("rust",),
    },
    stain_count=20,
    stain_radius=(2, 3),
    chip_chance=0.025,
    dead_chance=0.14,
    chip_keys=frozenset({"vend_body", "post_grey"}),
)

SCREEN_Y = -5
BACK = 6


def _add_pedestal(g: VoxelGrid) -> None:
    # Cast anchor baseplate on z=0..2 with chrome corner anchor bolts
    g.fill_box((-9, -7, 0), (8, BACK, 2), "vend_base")
    for bx in (-8, 7):
        for by in (-6, BACK - 1):
            g.set((bx, by, 2), "chrome")
    # Chamfered plinth collar (z=3..5)
    g.fill_box((-7, -5, 3), (6, 4, 4), "steel_dark")
    g.fill_box((-5, -3, 5), (4, 3, 5), "post_grey")

    # Armored column (z=6..30) with recessed side channels & rear conduit
    g.fill_box((-4, -3, 6), (3, 3, 30), "post_grey")
    for side_x in (-4, 3):
        g.recolor_box((side_x, -1, 9), (side_x, 1, 27), "steel_dark")
    g.recolor_box((-4, -3, 18), (3, 3, 19), "vend_base")
    # Rear power cable & chrome wall clamps
    g.fill_box((-1, 4, 3), (0, 5, 31), "cable_black")
    for z in (10, 20, 28):
        g.fill_box((-2, 4, z), (1, 5, z + 1), "chrome")


def _add_head_and_screen(g: VoxelGrid) -> None:
    # Console housing (x=-10..9, y=-5..6, z=31..53)
    g.fill_box((-10, SCREEN_Y, 31), (9, BACK, 53), "vend_body")
    # Rain visor / eyebrow hood jutting to y=-7
    g.fill_box((-10, SCREEN_Y - 2, 52), (9, BACK, 53), "bezel")
    g.fill_box((-10, SCREEN_Y - 1, 50), (-9, SCREEN_Y - 1, 51), "bezel")
    g.fill_box((8, SCREEN_Y - 1, 50), (9, SCREEN_Y - 1, 51), "bezel")
    # Neon magenta marquee strip under the hood
    g.recolor_box((-8, SCREEN_Y - 1, 52), (7, SCREEN_Y - 1, 52), "neon_magenta")
    # Top ventilation louvres
    for x in range(-7, 7, 3):
        g.recolor_box((x, -1, 53), (x + 1, 4, 53), "steel_dark")

    # Deeply recessed monitor bay (x=-8..7, z=37..50)
    g.clear_box((-8, SCREEN_Y, 37), (7, SCREEN_Y + 1, 50))
    g.recolor_box((-8, SCREEN_Y + 2, 37), (7, SCREEN_Y + 2, 50), "vend_glass")
    # Crisp bevel surround
    g.recolor_box((-9, SCREEN_Y, 36), (8, SCREEN_Y, 51), "bezel")
    g.recolor_box((-8, SCREEN_Y + 1, 36), (7, SCREEN_Y + 1, 36), "bezel")

    # Cyberpunk UI layout on recessed display plane y = SCREEN_Y + 2
    sy = SCREEN_Y + 2
    g.recolor_box((-7, sy, 48), (6, sy, 49), "neon_cyan")
    g.recolor_box((5, sy, 48), (6, sy, 49), "neon_magenta")
    # Code / directory lines + terminal map box
    for row, x1 in ((46, -1), (44, 1), (42, 0), (40, -2), (38, 1)):
        g.recolor_box((-7, sy, row), (x1, sy, row), "led_green")
    g.recolor_box((2, sy, 39), (6, sy, 45), "neon_cyan")
    g.recolor_box((3, sy, 40), (5, sy, 44), "vend_glass")
    g.set((4, sy, 42), "neon_magenta")


def _add_keypad_and_antenna(g: VoxelGrid) -> None:
    # Stepped keypad shelf jutting forward (z=28..35)
    g.fill_box((-9, -9, 28), (8, -2, 32), "vend_panel")
    g.fill_box((-9, -8, 33), (8, -4, 34), "vend_panel")
    g.fill_box((-8, -7, 35), (7, -4, 35), "steel_dark")
    # Tactile 4x2 raised keypad & trackball
    for kx in (-6, -4, -2, 0):
        g.fill_box((kx, -7, 35), (kx, -7, 35), "key_grey")
        g.set((kx, -6, 36), "key_grey")
    for kx in (-6, -4, -2, 0):
        g.set((kx, -8, 34), "chrome")
    # Card reader slot + indicator LEDs on right side of console deck
    g.fill_box((3, -7, 35), (6, -5, 35), "bezel")
    g.set((4, -6, 36), "chrome")
    g.set((6, -7, 35), "led_green")
    g.set((6, -5, 35), "led_amber")

    # Whip transceiver antenna on upper right roof
    g.fill_box((5, 2, 54), (7, 4, 55), "steel_dark")
    g.fill_box((6, 3, 56), (6, 3, 62), "chrome")
    g.fill_box((6, 3, 63), (6, 3, 64), "laser_red")


def _add_worn_detail(g: VoxelGrid) -> None:
    # Flickered-out corner of the recessed monitor glass + dead UI lines
    sy = SCREEN_Y + 2
    for x in range(1, 7):
        for z in range(44, 50):
            cur = g.get((x, sy, z))
            if cur == "neon_cyan":
                g.set((x, sy, z), "neon_cyan_off")
            elif cur == "neon_magenta":
                g.set((x, sy, z), "neon_magenta_off")
    # Taped keypad edge and spray tag on column
    g.recolor_box((-8, -9, 30), (-4, -9, 32), "tape_grey")
    for step in range(8):
        g.recolor_box((3, -2, 10 + step), (3, -1, 12 + step), "graffiti_pink")
    g.recolor_box((-8, -7, 0), (7, -5, 1), "rust")


def _clean_grid() -> VoxelGrid:
    g = VoxelGrid()
    _add_pedestal(g)
    _add_head_and_screen(g)
    _add_keypad_and_antenna(g)
    return hollow_grid(g, wall_thickness=2)


def build() -> list[ModelSpec]:
    return hd_variants(
        "street_terminal",
        CATEGORY,
        _clean_grid(),
        WEAR_RULES,
        add_worn_detail=_add_worn_detail,
        preview_dir=(0.8, -1.0, 0.45),
    )
