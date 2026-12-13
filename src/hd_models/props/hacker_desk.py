"""HD Hacker Desk: 2 x 1 world cells (1.76 x 0.88 m). User sits on -Y side.

Double-width workstation featuring heavy tubular C-legs, under-desk liquid
cooled PC tower, rear cable management tray, glowing magenta desk underglow,
articulated triple-monitor array showing terminal code/telemetry/UI wireframe,
mechanical keyboard, mouse pad, and ceramic coffee mug.
"""

from hd_models.common import hd_variants, hd_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec
from voxelkit.shapes import fill_cylinder, hollow_grid

CATEGORY = "props"
FOOTPRINT_CELLS = (2, 1)

WEAR_RULES = hd_wear_rules(
    {
        "desk_top": ("grime",),
        "steel_dark": ("rust",),
        "rack_black": ("grime",),
        "bezel": ("grime",),
    },
    stain_count=34,
    stain_radius=(2, 4),
    chip_chance=0.025,
    dead_chance=0.14,
    chip_keys=frozenset({"desk_top", "rack_black"}),
)

TOP_Z = 29  # tabletop sits on z=26..28


def _add_desk_and_tower(g: VoxelGrid) -> None:
    # Four tubular corner legs + heavy bottom runner rails + rear modesty panel
    for x0 in (-29, 25):
        for y0 in (-12, 9):
            g.fill_box((x0, y0, 0), (x0 + 3, y0 + 3, 25), "steel_dark")
        g.fill_box((x0, -12, 0), (x0 + 3, 12, 2), "steel_dark")
    g.fill_box((-26, 10, 12), (25, 11, 25), "steel_dark")

    # Thick desk slab (z=26..28) + magenta front neon lip
    g.fill_box((-30, -12, 26), (29, 12, 28), "desk_top")
    g.recolor_box((-30, -12, 26), (29, -12, 26), "bezel")
    g.recolor_box((-28, -12, 25), (27, -12, 25), "desk_top")
    g.fill_box((-27, -12, 25), (26, -12, 25), "neon_magenta")

    # Under-desk PC tower on the right (x=13..23, y=-8..9, z=0..24)
    g.fill_box((13, -8, 0), (23, 9, 24), "rack_black")
    g.recolor_box((14, -8, 2), (22, -8, 22), "rack_panel")
    g.recolor_box((20, -8, 3), (20, -8, 20), "neon_cyan")
    g.set((16, -8, 21), "led_green")
    g.fill_box((18, 9, 14), (19, 11, 25), "cable_black")


def _add_monitor(
    g: VoxelGrid, x0: int, x1: int, y_face: int, z0: int, z1: int
) -> None:
    mid_x = (x0 + x1) // 2
    # Foot & telescopic steel stand on desk surface TOP_Z
    g.fill_box((mid_x - 3, y_face + 1, TOP_Z), (mid_x + 3, y_face + 4, TOP_Z), "steel_dark")
    g.fill_box((mid_x - 1, y_face + 2, TOP_Z + 1), (mid_x + 1, y_face + 3, z0 - 1), "chrome_dark")
    # Display housing & recessed glass
    g.fill_box((x0, y_face, z0), (x1, y_face + 2, z1), "bezel")
    g.clear_box((x0 + 1, y_face, z0 + 1), (x1 - 1, y_face, z1 - 1))
    g.recolor_box((x0 + 1, y_face + 1, z0 + 1), (x1 - 1, y_face + 1, z1 - 1), "vend_glass")


def _add_monitors_and_peripherals(g: VoxelGrid) -> None:
    # Center wide monitor (y_face=4, recessed screen y=5)
    _add_monitor(g, -11, 10, 4, 34, 49)
    cy = 5
    for z, x1 in ((46, -1), (44, 3), (42, 1), (40, 6), (38, 0), (36, 4)):
        g.recolor_box((-8, cy, z), (x1, cy, z), "led_green")
    g.recolor_box((4, cy, 43), (8, cy, 46), "neon_cyan")

    # Left angled/offset wing monitor (equal footprint balance)
    _add_monitor(g, -28, -13, 2, 33, 47)
    ly = 3
    for col, top_z in enumerate((38, 41, 44, 40, 45, 39, 43)):
        x = -25 + col * 2
        g.recolor_box((x, ly, 35), (x, ly, top_z), "neon_magenta")

    # Right vertical coding/map wing monitor
    _add_monitor(g, 12, 27, 2, 33, 48)
    ry = 3
    g.recolor_box((14, ry, 35), (25, ry, 46), "neon_cyan")
    g.recolor_box((16, ry, 42), (23, ry, 44), "vend_glass")
    g.recolor_box((16, ry, 37), (22, ry, 39), "vend_glass")
    g.set((19, ry, 38), "led_amber")

    # Mechanical keyboard with glowing cyan under-key bar & ergonomic mouse
    g.fill_box((-10, -9, TOP_Z), (7, -4, TOP_Z + 1), "bezel")
    for x in range(-9, 7, 2):
        for y in (-8, -6):
            g.set((x, y, TOP_Z + 1), "key_grey")
    g.recolor_box((-10, -9, TOP_Z), (7, -9, TOP_Z), "neon_cyan")
    g.fill_box((11, -9, TOP_Z), (17, -4, TOP_Z), "bezel")
    g.fill_box((13, -8, TOP_Z + 1), (15, -5, TOP_Z + 1), "key_grey")
    g.set((14, -8, TOP_Z + 1), "led_amber")

    # Cylindrical coffee mug + stacked drive cartridges on left
    fill_cylinder(g, (-17.0, -7.0), TOP_Z, TOP_Z + 3, 1.5, "tech_white", axis="z")
    g.recolor_box((-18, -8, TOP_Z + 3), (-16, -6, TOP_Z + 3), "wood_dark")
    g.fill_box((-25, -8, TOP_Z), (-21, -5, TOP_Z + 1), "tape_grey")
    g.recolor_box((-25, -8, TOP_Z + 1), (-21, -7, TOP_Z + 1), "cap_red")


def _add_worn_detail(g: VoxelGrid) -> None:
    # Coffee stains on desk + dead left monitor quadrant + taped corner bezel
    g.recolor_box((-20, -10, 28), (-14, -4, 28), "grime")
    for x in range(-25, -18):
        for z in range(38, 46):
            if g.get((x, 3, z)) == "neon_magenta":
                g.set((x, 3, z), "neon_magenta_off")
    g.recolor_box((-28, 2, 33), (-25, 2, 37), "tape_grey")
    g.recolor_box((-29, -12, 0), (-26, -9, 4), "rust")
    for step in range(8):
        g.recolor_box((13, -6 + step, 6 + step), (13, -6 + step, 7 + step), "graffiti_pink")


def _clean_grid() -> VoxelGrid:
    g = VoxelGrid()
    _add_desk_and_tower(g)
    _add_monitors_and_peripherals(g)
    return hollow_grid(g, wall_thickness=2)


def build() -> list[ModelSpec]:
    return hd_variants(
        "hacker_desk",
        CATEGORY,
        _clean_grid(),
        WEAR_RULES,
        add_worn_detail=_add_worn_detail,
        preview_dir=(0.8, -1.0, 0.5),
    )
