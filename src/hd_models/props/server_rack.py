"""HD Server Rack: 1 x 1 world cell (0.88 x 0.88 m, ~1.84 m tall). Powered.

Freestanding 42U telecom/compute rack with corner leveling feet, structural
pillars, 8 distinct recessed server blades/switches/UPS modules with status
LEDs & front patch cables, slatted side exhaust louvers, dual rear cooling fan
grilles, and a rooftop overhead cable tray & umbilical bundle.
"""

from hd_models.common import hd_variants, hd_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec
from voxelkit.shapes import fill_cylinder, hollow_grid

CATEGORY = "props"
FOOTPRINT_CELLS = (1, 1)

WEAR_RULES = hd_wear_rules(
    {
        "rack_black": ("grime",),
        "rack_panel": ("grime", "rust"),
        "steel_dark": ("rust",),
    },
    stain_count=24,
    stain_radius=(2, 3),
    chip_chance=0.02,
    dead_chance=0.16,
    chip_keys=frozenset({"rack_black", "rack_panel"}),
)

LEFT, RIGHT = -13, 12
FRONT, BACK = -12, 12
TOP_Z = 62


def _add_chassis_and_fans(g: VoxelGrid) -> None:
    # Leveling feet + steel corner frame
    for x0 in (LEFT, RIGHT - 2):
        for y0 in (FRONT + 1, BACK - 3):
            g.fill_box((x0, y0, 0), (x0 + 2, y0 + 2, 1), "steel_dark")
    g.fill_box((LEFT, FRONT, 2), (RIGHT, BACK, TOP_Z), "rack_black")
    for x in (LEFT, RIGHT):
        g.recolor_box((x, FRONT, 2), (x, FRONT, TOP_Z), "steel_dark")
    g.recolor_box((LEFT, FRONT, 2), (RIGHT, FRONT, 4), "steel_dark")
    g.recolor_box((LEFT, FRONT, TOP_Z - 1), (RIGHT, FRONT, TOP_Z), "steel_dark")

    # Louvered side exhaust panels (left/right)
    for side_x in (LEFT, RIGHT):
        g.recolor_box((side_x, -8, 8), (side_x, 8, TOP_Z - 6), "rack_panel")
        for z in range(10, TOP_Z - 7, 4):
            g.recolor_box((side_x, -7, z), (side_x, 7, z), "rack_black")

    # Rear twin circular cooling fan shrouds
    for fz in (22, 46):
        fill_cylinder(g, (-0.5, float(fz)), BACK, BACK, 6.0, "steel_dark", axis="y")
        fill_cylinder(g, (-0.5, float(fz)), BACK, BACK, 4.5, "rack_panel", axis="y")
        g.set((0, BACK, fz), "chrome")


def _add_server_bays(g: VoxelGrid) -> None:
    # 8 recessed hardware bays stacked along FRONT (y = -12)
    bay_zs = range(7, TOP_Z - 6, 6)
    for idx, z0 in enumerate(bay_zs):
        g.clear_box((LEFT + 2, FRONT, z0), (RIGHT - 2, FRONT, z0 + 4))
        fy = FRONT + 1
        g.recolor_box((LEFT + 2, fy, z0), (RIGHT - 2, fy, z0 + 4), "rack_panel")
        g.recolor_box((LEFT + 2, fy, z0 + 4), (RIGHT - 2, fy, z0 + 4), "bezel")
        # Horizontal drive slots + grab handles
        g.fill_box((LEFT + 2, FRONT, z0 + 1), (LEFT + 2, FRONT, z0 + 3), "chrome")
        g.fill_box((RIGHT - 2, FRONT, z0 + 1), (RIGHT - 2, FRONT, z0 + 3), "chrome")
        g.recolor_box((-5, fy, z0 + 1), (4, fy, z0 + 2), "rack_black")
        # Multi-color status LEDs & telemetry readouts
        g.set((-9, fy, z0 + 2), "led_green")
        g.set((-7, fy, z0 + 2), "led_amber" if idx % 3 == 0 else "led_green")
        if idx % 2 == 1:
            g.recolor_box((6, fy, z0 + 2), (8, fy, z0 + 2), "neon_cyan")
        if idx == 4:
            g.set((-7, fy, z0 + 3), "laser_red")
        # Top patch-cable switch loop
        if idx == 6:
            g.fill_box((-4, FRONT, z0 + 1), (-4, FRONT, z0 + 3), "cable_black")
            g.fill_box((2, FRONT, z0 + 1), (2, FRONT, z0 + 3), "neon_cyan")


def _add_roof_cables(g: VoxelGrid) -> None:
    # Top cable grommet collar + rising cable bundles
    g.fill_box((-6, 1, TOP_Z + 1), (5, 7, TOP_Z + 2), "steel_dark")
    g.fill_box((-4, 2, TOP_Z + 3), (-2, 4, TOP_Z + 6), "cable_black")
    g.fill_box((1, 2, TOP_Z + 3), (3, 4, TOP_Z + 5), "cable_black")
    g.recolor_box((-4, 2, TOP_Z + 4), (-2, 4, TOP_Z + 4), "chrome")
    g.recolor_box((1, 2, TOP_Z + 4), (3, 4, TOP_Z + 4), "chrome")


def _add_worn_detail(g: VoxelGrid) -> None:
    # Dead server bays 3 & 5 + fault red LED + duct tape holding crooked faceplate
    fy = FRONT + 1
    for z in (19, 31):
        for x in range(-10, 10):
            for zz in range(z, z + 4):
                cur = g.get((x, fy, zz))
                if cur == "led_green":
                    g.set((x, fy, zz), "led_green_off")
                elif cur == "neon_cyan":
                    g.set((x, fy, zz), "neon_cyan_off")
    g.recolor_box((-4, FRONT, 25), (3, FRONT, 26), "tape_grey")
    g.recolor_box((LEFT, FRONT, 2), (RIGHT, FRONT, 4), "rust")
    for step in range(8):
        g.recolor_box((RIGHT, -6 + step, 14 + step), (RIGHT, -5 + step, 16 + step), "graffiti_pink")


def _clean_grid() -> VoxelGrid:
    g = VoxelGrid()
    _add_chassis_and_fans(g)
    _add_server_bays(g)
    _add_roof_cables(g)
    return hollow_grid(g, wall_thickness=2)


def build() -> list[ModelSpec]:
    return hd_variants(
        "server_rack",
        CATEGORY,
        _clean_grid(),
        WEAR_RULES,
        add_worn_detail=_add_worn_detail,
        preview_dir=(0.8, -1.0, 0.45),
    )
