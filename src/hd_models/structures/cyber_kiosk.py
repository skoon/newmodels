"""Cyberpunk HD Street Ramen Kiosk: 3 x 2 world cells (2.64 x 1.76 m), ~3.0 m tall.

Authored at 2x HD resolution (2.75 cm/voxel, 32 voxels per 0.88 m cell) with
greedy meshing enabled. Demonstrates sculpting primitives (ramps, arches,
cylinders, hollowing, and modular stamping) while reusing the cyberpunk theme
palette and render preset.
"""

from hd_models.common import hd_variants, hd_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec
from voxelkit.shapes import fill_arch, fill_cylinder, fill_ramp, hollow_grid, stamp

CATEGORY = "structures"
FOOTPRINT_CELLS = (3, 2)
COUNTER_TOP_Z = 34

WEAR_RULES = hd_wear_rules(
    {
        "vend_body": ("grime", "rust"),
        "vend_panel": ("grime", "rust"),
        "steel": ("rust", "grime"),
        "steel_dark": ("rust",),
        "seat_red": ("grime",),
        "wood_top": ("grime",),
    },
    stain_count=48,
    stain_radius=(2, 4),
    chip_chance=0.025,
    dead_chance=0.14,
    chip_keys=frozenset({"vend_body", "vend_panel", "steel_dark"}),
)


def _make_ac_unit() -> VoxelGrid:
    """Reusable rooftop AC condenser module (18 x 12 x 14 voxels)."""
    ac = VoxelGrid()
    ac.fill_box((0, 0, 0), (17, 11, 13), "tech_grey")
    ac.recolor_box((0, 0, 0), (17, 11, 1), "steel_dark")
    # Recessed intake fan grille on front (-Y)
    ac.fill_box((2, 0, 3), (11, 0, 11), "rack_black")
    fill_cylinder(ac, (6.5, 7.0), 0, 0, 3.6, "steel_dark", axis="y")
    ac.recolor_box((6, 0, 6), (7, 0, 7), "chrome")
    # Vertical louver vents on right side of front panel
    for z in range(3, 12, 2):
        ac.recolor_box((13, 0, z), (16, 0, z), "rack_black")
    # Small green power LED
    ac.set((15, 0, 12), "led_green")
    # Side pipe stub
    fill_cylinder(ac, (5.5, 4.0), 18, 20, 1.0, "pipe_steel", axis="x")
    return ac


def _make_stool() -> VoxelGrid:
    """Reusable counter stool (10 x 10 x 24 voxels = ~0.66 m tall)."""
    s = VoxelGrid()
    # Crossed floor base
    s.fill_box((1, 4, 0), (8, 5, 1), "steel_dark")
    s.fill_box((4, 1, 0), (5, 8, 1), "steel_dark")
    # Central chrome post + footrest ring
    fill_cylinder(s, (4.5, 4.5), 2, 20, 1.1, "chrome", axis="z")
    fill_cylinder(s, (4.5, 4.5), 7, 8, 3.2, "steel_dark", axis="z")
    fill_cylinder(s, (4.5, 4.5), 7, 8, 2.0, "chrome", axis="z")
    # Padded seat cushion
    fill_cylinder(s, (4.5, 4.5), 21, 23, 4.2, "seat_red", axis="z")
    fill_cylinder(s, (4.5, 4.5), 21, 21, 4.2, "steel_dark", axis="z")
    return s


def _add_base_and_walls(g: VoxelGrid) -> None:
    # Concrete / dark steel street plinth (spans most of 3x2 cells: x=-46..45, y=-28..31)
    g.fill_box((-46, -28, 0), (45, 31, 3), "vend_base")
    g.recolor_box((-46, -28, 3), (45, -28, 3), "steel_dark")
    g.recolor_box((-46, -28, 3), (-46, 31, 3), "steel_dark")
    g.recolor_box((45, -28, 3), (45, 31, 3), "steel_dark")

    # Main structural booth shell (x=-42..41, y=-14..29, z=4..84)
    g.fill_box((-42, -14, 4), (41, 29, 84), "vend_body")
    # Carve hollow interior room (keep walls >= 3 voxels thick for structural wear safety)
    g.clear_box((-38, -11, 5), (37, 25, 80))

    # Exterior horizontal panel seams & corner armor ribs
    for z in (16, 34, 52, 70, 82):
        g.recolor_box((-42, -14, z), (41, 29, z + 1), "vend_panel")
    for x0, x1 in ((-42, -39), (38, 41)):
        g.recolor_box((x0, -14, 4), (x1, -11, 84), "steel_dark")
        g.recolor_box((x0, 26, 4), (x1, 29, 84), "steel_dark")

    # Arched front serving window carved through front wall (x=-34..33, z=35..70)
    g.clear_box((-34, -14, 35), (33, -11, 70))
    fill_arch(g, (-36, -14, 35), (35, -12, 73), "x", "steel_dark", thickness=3)
    # Chrome accent lip around the arch opening
    fill_arch(g, (-34, -14, 35), (33, -14, 71), "x", "chrome", thickness=1)


def _add_counter_and_interior(g: VoxelGrid) -> None:
    # Lower front wainscot panels & kickplate
    g.recolor_box((-36, -14, 4), (35, -14, 8), "vend_base")
    for x0 in range(-32, 32, 16):
        g.recolor_box((x0, -14, 11), (x0 + 12, -14, 29), "vend_panel")
        g.recolor_box((x0 + 1, -14, 12), (x0 + 11, -14, 28), "steel_dark")

    # Projecting wooden serving counter (y=-24..-10, z=31..34)
    g.fill_box((-38, -24, 32), (37, -10, COUNTER_TOP_Z), "wood_top")
    g.fill_box((-38, -24, 31), (37, -15, 31), "steel_dark")
    # Under-counter glowing cyan accent strip
    g.fill_box((-34, -22, 30), (33, -22, 30), "neon_cyan")
    # Support brackets under counter overhang
    for x in (-34, -12, 11, 33):
        fill_ramp(g, (x - 1, -22, 22), (x + 1, -15, 30), "y", "steel_dark", ascending=True)

    # Interior tiled backsplash & prep bench
    g.fill_box((-37, 24, 5), (36, 25, 79), "tech_grey")
    for z in range(36, 76, 6):
        g.recolor_box((-37, 24, z), (36, 24, z), "steel_dark")
    # Inner prep counter
    g.fill_box((-37, 8, 5), (36, 23, 32), "steel")
    g.clear_box((-35, 10, 6), (34, 21, 30))
    g.recolor_box((-37, 8, 31), (36, 23, 32), "chrome")

    # Glowing overhead interior light bar illuminating the serving bay
    g.fill_box((-30, -6, 76), (29, -4, 77), "neon_yellow")

    # Illuminated menu boards on the back interior wall
    for x0, accent in ((-30, "neon_cyan"), (-8, "neon_magenta"), (14, "neon_yellow")):
        g.fill_box((x0, 22, 50), (x0 + 16, 23, 66), "bezel")
        g.fill_box((x0 + 2, 22, 62), (x0 + 14, 22, 63), accent)
        g.fill_box((x0 + 2, 22, 58), (x0 + 11, 22, 58), "tech_white")
        g.fill_box((x0 + 2, 22, 55), (x0 + 13, 22, 55), "tech_white")
        g.fill_box((x0 + 2, 22, 52), (x0 + 9, 22, 52), accent)

    # Noodle boiler pot (cylinder) + ladle + serving bowls
    fill_cylinder(g, (-16.0, 15.0), 33, 42, 5.2, "chrome", axis="z")
    fill_cylinder(g, (-16.0, 15.0), 35, 42, 4.0, "steel_dark", axis="z")
    fill_cylinder(g, (-16.0, 15.0), 39, 40, 3.8, "led_amber", axis="z")  # hot broth glow

    for bx, color in ((-20, "cap_red"), (-6, "apron_cream"), (16, "cap_red")):
        fill_cylinder(g, (float(bx), -18.0), 35, 37, 2.6, color, axis="z")
        fill_cylinder(g, (float(bx), -18.0), 37, 37, 1.8, "apron_cream", axis="z")

    # Two bolted counter stools in front of the counter (y=-28..-19)
    stool = _make_stool()
    stamp(g, stool, (-28, -28, 4))
    stamp(g, stool, (18, -28, 4))


def _add_awning_and_roof(g: VoxelGrid) -> None:
    # Sloped front awning projecting over customers (y=-31..-14, z=73..83)
    fill_ramp(g, (-44, -31, 73), (43, -14, 83), "y", "seat_red", ascending=True)
    # Trim underside so awning is a clean sloped canopy rather than a thick block
    fill_ramp(g, (-44, -31, 70), (43, -14, 79), "y", "_carve", ascending=True)
    for pos, key in list(g.items()):
        if key == "_carve":
            g.remove(pos)
    # Re-solidify awning top skin + alternating stripes
    for y in range(-31, -13):
        t = (y - (-31)) / 17.0
        top_z = 73 + round(t * 10)
        for x in range(-44, 44):
            stripe = "seat_red" if ((x + 44) // 6) % 2 == 0 else "vend_panel"
            g.fill_box((x, y, top_z - 2), (x, y, top_z), stripe)

    # Leading fascia with neon magenta strip
    g.fill_box((-44, -31, 70), (43, -31, 73), "bezel")
    g.fill_box((-42, -31, 71), (41, -31, 72), "neon_magenta")

    # Roof parapet rim (z=85..89)
    g.fill_box((-43, -15, 85), (42, 30, 89), "steel_dark")
    g.clear_box((-39, -11, 85), (38, 26, 89))

    # Rooftop AC unit (left rear)
    ac = _make_ac_unit()
    stamp(g, ac, (-36, 10, 85))

    # Rooftop stainless exhaust chimney + bent hood (right rear)
    fill_cylinder(g, (28.5, 16.5), 85, 102, 4.2, "pipe_steel", axis="z")
    fill_cylinder(g, (28.5, 16.5), 86, 87, 5.0, "steel_dark", axis="z")
    fill_cylinder(g, (28.5, 16.5), 98, 99, 4.8, "chrome", axis="z")
    g.fill_box((23, 12, 102), (34, 21, 105), "steel_dark")
    g.recolor_box((24, 12, 103), (33, 12, 104), "rack_black")

    # Tall rooftop neon sign frame (x=-34..18, y=-13..-10, z=85..107)
    for x in (-32, -8, 16):
        g.fill_box((x, -12, 85), (x + 2, -10, 106), "steel_dark")
    g.fill_box((-34, -13, 91), (18, -11, 107), "bezel")
    # Glowing cyan outer frame
    g.recolor_box((-34, -13, 91), (18, -13, 92), "neon_cyan")
    g.recolor_box((-34, -13, 106), (18, -13, 107), "neon_cyan")
    g.recolor_box((-34, -13, 91), (-33, -13, 107), "neon_cyan")
    g.recolor_box((17, -13, 91), (18, -13, 107), "neon_cyan")
    # Stylized geometric neon glyphs inside the billboard
    # Left glyph (magenta)
    g.recolor_box((-29, -13, 102), (-19, -13, 103), "neon_magenta")
    g.recolor_box((-25, -13, 95), (-23, -13, 103), "neon_magenta")
    g.recolor_box((-29, -13, 95), (-19, -13, 96), "neon_magenta")
    # Center glyph (yellow ramen bowl icon)
    g.recolor_box((-13, -13, 95), (-3, -13, 98), "neon_yellow")
    g.recolor_box((-11, -13, 94), (-5, -13, 94), "neon_yellow")
    g.recolor_box((-12, -13, 100), (-11, -13, 103), "neon_cyan")
    g.recolor_box((-8, -13, 101), (-7, -13, 104), "neon_cyan")
    g.recolor_box((-4, -13, 100), (-3, -13, 103), "neon_cyan")
    # Right glyph (magenta)
    g.recolor_box((3, -13, 102), (13, -13, 103), "neon_magenta")
    g.recolor_box((3, -13, 95), (5, -13, 103), "neon_magenta")
    g.recolor_box((11, -13, 95), (13, -13, 103), "neon_magenta")
    g.recolor_box((3, -13, 98), (13, -13, 99), "neon_magenta")


def _add_side_details(g: VoxelGrid) -> None:
    # Left side (-X): staff service door + access keypad + external conduit
    g.recolor_box((-42, 0, 4), (-42, 22, 64), "steel_dark")
    g.recolor_box((-42, 2, 4), (-42, 20, 62), "rack_panel")
    g.recolor_box((-42, 4, 34), (-42, 5, 39), "chrome")  # door handle
    g.fill_box((-43, -4, 38), (-43, -2, 43), "bezel")
    g.set((-43, -3, 41), "led_amber")
    # Vertical exterior conduit pipe
    fill_cylinder(g, (-43.0, -7.0), 4, 84, 1.0, "pipe_steel", axis="z")

    # Right side (+X): electrical junction box + twin vertical pipes
    g.fill_box((42, 2, 32), (44, 18, 54), "steel_dark")
    g.recolor_box((44, 4, 34), (44, 16, 52), "vend_panel")
    g.set((44, 6, 49), "led_green")
    g.set((44, 9, 49), "laser_red")
    fill_cylinder(g, (43.0, 22.0), 4, 84, 1.1, "pipe_steel", axis="z")
    fill_cylinder(g, (43.0, 26.0), 4, 84, 0.9, "chrome", axis="z")

    # Rear (+Y): vent grille & structural pilasters
    for x in (-30, -10, 10, 30):
        g.fill_box((x, 30, 4), (x + 2, 30, 84), "steel_dark")
    for z in range(44, 62, 3):
        g.recolor_box((-8, 29, z), (8, 29, z), "rack_black")


def _add_worn_detail(g: VoxelGrid) -> None:
    # Graffiti tag along the lower right exterior wall
    for step in range(12):
        g.recolor_box(
            (41, -8 + step, 10 + (step % 5)),
            (41, -7 + step, 13 + (step % 5)),
            "graffiti_pink",
        )
    # Rust streaks running down from the roof & right junction box
    g.recolor_box((41, 4, 12), (44, 16, 31), "rust")
    g.recolor_box((-42, -10, 4), (-42, -4, 24), "grime")
    # Duct-taped counter corner repair
    g.recolor_box((-38, -24, 32), (-31, -24, 34), "tape_grey")
    # Flickered-out section of roof sign border
    g.recolor_box((6, -13, 106), (16, -13, 107), "neon_cyan_off")


def _clean_kiosk() -> VoxelGrid:
    g = VoxelGrid()
    _add_base_and_walls(g)
    _add_counter_and_interior(g)
    _add_awning_and_roof(g)
    _add_side_details(g)
    # Strip unreachable fully-interior voxels while keeping >= 2-voxel wall thickness
    return hollow_grid(g, wall_thickness=2)


def build() -> list[ModelSpec]:
    return hd_variants(
        "cyber_kiosk",
        CATEGORY,
        _clean_kiosk(),
        WEAR_RULES,
        add_worn_detail=_add_worn_detail,
        preview_dir=(0.75, -1.0, 0.45),
    )
