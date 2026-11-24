"""Cyberpunk HD Neon Arcade Storefront: 4 x 2 world cells (3.52 x 1.76 m), ~3.3 m tall.

Two-tier street arcade featuring a grand central archway, recessed glass display
bays, an interior row of stamped arcade cabinets with glowing CRT screens,
mirrored vertical neon light pylons, a sloped canopy, and a rooftop marquee.
"""

from hd_models.common import hd_variants, hd_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec
from voxelkit.shapes import fill_arch, fill_cylinder, fill_ramp, hollow_grid, mirror_x, stamp

CATEGORY = "structures"
FOOTPRINT_CELLS = (4, 2)

WEAR_RULES = hd_wear_rules(
    {
        "corp_navy": ("grime", "rust"),
        "corp_plate": ("grime", "rust"),
        "steel_dark": ("rust",),
        "vend_panel": ("grime",),
        "rack_panel": ("grime",),
    },
    stain_count=56,
    stain_radius=(2, 4),
    chip_chance=0.025,
    dead_chance=0.14,
    chip_keys=frozenset({"corp_navy", "corp_plate", "steel_dark"}),
)


def _make_arcade_cabinet(screen_key: str, accent_key: str) -> VoxelGrid:
    """Reusable indoor arcade machine (14 x 12 x 42 voxels = ~1.15 m tall)."""
    cab = VoxelGrid()
    # Lower cabinet body
    cab.fill_box((0, 0, 0), (13, 11, 20), "rack_black")
    cab.recolor_box((1, 0, 2), (12, 0, 18), "corp_navy")
    # Coin door
    cab.fill_box((4, 0, 5), (9, 0, 13), "steel_dark")
    cab.set((6, 0, 10), "led_amber")
    cab.set((7, 0, 10), "led_amber")
    # Control deck jutting forward (-Y)
    cab.fill_box((0, -3, 19), (13, 11, 22), "rack_panel")
    cab.recolor_box((1, -3, 22), (12, -1, 22), "bezel")
    # Joystick & arcade buttons
    cab.fill_box((3, -2, 23), (3, -2, 25), "chrome")
    cab.set((3, -2, 26), accent_key)
    cab.set((8, -2, 23), accent_key)
    cab.set((10, -2, 23), screen_key)
    # Upper CRT screen housing & marquee hood
    cab.fill_box((0, 1, 23), (13, 11, 36), "rack_black")
    cab.fill_box((0, -2, 37), (13, 11, 41), "rack_black")
    # Recessed glowing CRT screen
    cab.fill_box((2, 1, 25), (11, 2, 34), screen_key)
    # Glowing upper marquee header
    cab.fill_box((2, -2, 38), (11, -2, 40), accent_key)
    # Side T-molding trim
    for x in (0, 13):
        cab.recolor_box((x, 0, 0), (x, 0, 36), accent_key)
        cab.recolor_box((x, -2, 37), (x, -2, 41), accent_key)
    return cab


def _add_symmetric_shell(g: VoxelGrid) -> None:
    """Build the +X half of the facade and mirror across x = 0.0."""
    half = VoxelGrid()
    # Street sidewalk plinth (x=0..61, y=-30..31, z=0..3)
    half.fill_box((0, -30, 0), (61, 31, 3), "vend_base")
    half.recolor_box((0, -30, 3), (61, -29, 3), "steel_dark")
    half.recolor_box((60, -30, 3), (61, 31, 3), "steel_dark")

    # Main building shell (x=0..58, y=-12..29, z=4..88)
    half.fill_box((0, -12, 4), (58, 29, 88), "corp_navy")
    # Horizontal architectural belt courses
    for z in (18, 38, 58, 76, 86):
        half.recolor_box((0, -12, z), (58, 29, z + 1), "corp_plate")

    # Outer corner armored buttress column + cylindrical neon pylon
    half.fill_box((50, -15, 4), (58, 29, 90), "steel_dark")
    half.recolor_box((52, -15, 8), (56, -15, 84), "rack_black")
    fill_cylinder(half, (54.0, -16.0), 10, 82, 1.8, "neon_magenta", axis="z")
    for z_ring in range(14, 82, 16):
        fill_cylinder(half, (54.0, -16.0), z_ring, z_ring + 1, 2.4, "chrome", axis="z")

    # Flanking front display window bay (x=22..47, y=-13..-10, z=16..58)
    half.fill_box((22, -14, 14), (47, -11, 60), "steel_dark")
    half.fill_box((25, -14, 17), (44, -12, 57), "vend_glass")
    # Neon window frame & display bars inside glass
    half.recolor_box((25, -14, 17), (44, -14, 18), "neon_cyan")
    half.recolor_box((25, -14, 56), (44, -14, 57), "neon_cyan")
    half.recolor_box((26, -13, 34), (43, -13, 36), "neon_magenta")
    half.recolor_box((29, -13, 42), (40, -13, 43), "neon_yellow")

    # Projecting sloped canopy over front walk (x=0..56, y=-26..-12, z=62..74)
    for y in range(-26, -11):
        t = (y - (-26)) / 14.0
        top_z = 64 + round(t * 10)
        for x in range(0, 57):
            key = "corp_plate" if (x // 6) % 2 == 0 else "steel_dark"
            half.fill_box((x, y, top_z - 2), (x, y, top_z), key)
    # Canopy front fascia with dual neon strips
    half.fill_box((0, -27, 62), (56, -26, 66), "bezel")
    half.fill_box((0, -27, 63), (54, -27, 63), "neon_cyan")
    half.fill_box((0, -27, 65), (54, -27, 65), "neon_magenta")

    # Roof parapet wall (z=89..93)
    half.fill_box((0, -13, 89), (58, 30, 93), "steel_dark")
    half.clear_box((0, -9, 89), (53, 26, 93))

    full = mirror_x(half, axis_x=0.0)
    stamp(g, full)


def _carve_interior_and_arch(g: VoxelGrid) -> None:
    # Carve hollow main arcade hall (keep outer walls >= 3 voxels thick)
    g.clear_box((-48, -9, 5), (47, 25, 84))

    # Carve central entrance opening (x=-20..19, y=-14..-9, z=4..60)
    g.clear_box((-20, -14, 4), (19, -9, 60))
    fill_arch(g, (-22, -14, 4), (21, -10, 62), "x", "steel_dark", thickness=3)
    fill_arch(g, (-20, -14, 4), (19, -14, 60), "x", "neon_cyan", thickness=1)

    # Checkered arcade floor tiles inside entrance & hall
    for x in range(-48, 48):
        for y in range(-14, 26):
            tile = "rack_black" if ((x // 6) + (y // 6)) % 2 == 0 else "corp_navy"
            g.set((x, y, 4), tile)
    # Glowing floor welcome runner strip at entrance threshold
    g.fill_box((-14, -14, 4), (13, -12, 4), "neon_magenta")

    # Interior ceiling light strips
    for x0 in (-36, -6, 24):
        g.fill_box((x0, -2, 82), (x0 + 11, 18, 83), "neon_cyan")

    # Stamp 3 detailed arcade cabinets along the interior back wall
    cab_left = _make_arcade_cabinet("neon_cyan", "neon_magenta")
    cab_mid = _make_arcade_cabinet("neon_yellow", "neon_cyan")
    cab_right = _make_arcade_cabinet("led_green", "neon_magenta")
    stamp(g, cab_left, (-38, 12, 5))
    stamp(g, cab_mid, (-7, 12, 5))
    stamp(g, cab_right, (24, 12, 5))

    # Interior back-wall neon trim band above cabinets
    g.fill_box((-44, 24, 54), (43, 25, 58), "bezel")
    g.fill_box((-42, 24, 55), (41, 24, 57), "neon_magenta")


def _add_rooftop_and_asymmetric_details(g: VoxelGrid) -> None:
    # Wide rooftop neon marquee sign (x=-44..43, y=-11..-8, z=89..118)
    for x in (-40, -14, 12, 38):
        g.fill_box((x, -10, 89), (x + 2, -8, 116), "steel_dark")
    g.fill_box((-44, -12, 95), (43, -10, 118), "bezel")
    # Outer neon border
    g.recolor_box((-44, -12, 95), (43, -12, 96), "neon_magenta")
    g.recolor_box((-44, -12, 117), (43, -12, 118), "neon_magenta")
    g.recolor_box((-44, -12, 95), (-43, -12, 118), "neon_magenta")
    g.recolor_box((42, -12, 95), (43, -12, 118), "neon_magenta")

    # Pixel-art joystick & star/arcade glyphs across the marquee
    # Left joystick icon
    g.recolor_box((-36, -12, 99), (-24, -12, 102), "chrome")
    g.recolor_box((-31, -12, 103), (-29, -12, 109), "chrome")
    fill_cylinder(g, (-30.0, 111.5), -12, -12, 3.0, "laser_red", axis="y")
    # Center glowing chữ/glyphs (cyan + yellow)
    for x0, color in ((-16, "neon_cyan"), (-2, "neon_yellow"), (12, "neon_cyan")):
        g.recolor_box((x0, -12, 100), (x0 + 9, -12, 113), color)
        g.recolor_box((x0 + 3, -12, 103), (x0 + 6, -12, 110), "bezel")
    # Right space-invader / cyber emblem
    g.recolor_box((27, -12, 103), (37, -12, 110), "led_green")
    g.set((29, -12, 108), "bezel")
    g.set((35, -12, 108), "bezel")
    g.recolor_box((25, -12, 100), (27, -12, 104), "led_green")
    g.recolor_box((37, -12, 100), (39, -12, 104), "led_green")

    # Rooftop cylindrical HVAC ducting & twin cooling towers
    fill_cylinder(g, (-28.0, 14.0), 89, 102, 5.5, "steel_dark", axis="z")
    fill_cylinder(g, (-28.0, 14.0), 102, 103, 4.5, "rack_black", axis="z")
    fill_cylinder(g, (16.0, 93.0), -10, 28, 3.2, "pipe_steel", axis="x")
    fill_cylinder(g, (32.0, 16.0), 89, 105, 4.5, "pipe_steel", axis="z")
    fill_cylinder(g, (32.0, 16.0), 98, 99, 5.0, "chrome", axis="z")


def _add_worn_detail(g: VoxelGrid) -> None:
    # Graffiti splash on lower right corner buttress
    for step in range(14):
        g.recolor_box(
            (58, -10 + step, 12 + (step % 6)),
            (58, -8 + step, 16 + (step % 6)),
            "graffiti_pink",
        )
    # Rust streaks down left pylon and rooftop HVAC
    g.recolor_box((-58, -14, 8), (-51, 10, 28), "rust")
    g.recolor_box((-34, 8, 89), (-22, 20, 96), "rust")
    # Dead neon segment on upper right marquee border
    g.recolor_box((18, -12, 117), (38, -12, 118), "neon_magenta_off")
    # Boarded/taped window corner
    g.recolor_box((26, -14, 19), (35, -14, 22), "tape_grey")


def _clean_arcade() -> VoxelGrid:
    g = VoxelGrid()
    _add_symmetric_shell(g)
    _carve_interior_and_arch(g)
    _add_rooftop_and_asymmetric_details(g)
    return hollow_grid(g, wall_thickness=2)


def build() -> list[ModelSpec]:
    return hd_variants(
        "neon_arcade",
        CATEGORY,
        _clean_arcade(),
        WEAR_RULES,
        add_worn_detail=_add_worn_detail,
        preview_dir=(0.72, -1.0, 0.45),
    )
