"""HD Bar Stool: 1 x 1 world cell (28 voxels tall = 0.77 m seat height). Unpowered.

Stepped circular pedestal base, central pneumatic column with height-adjust
lever, circular chrome footrest ring on 4 radial spokes, and a thick tufted red
vinyl cushion with piping.
"""

from hd_models.common import hd_variants, hd_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec
from voxelkit.shapes import fill_cylinder, hollow_grid

CATEGORY = "props"
FOOTPRINT_CELLS = (1, 1)

WEAR_RULES = hd_wear_rules(
    {
        "seat_red": ("grime",),
        "pipe_steel": ("rust",),
        "chrome_dark": ("rust",),
        "steel_dark": ("rust",),
    },
    stain_count=12,
    stain_radius=(2, 3),
    chip_chance=0.02,
    chip_keys=frozenset({"seat_red"}),
)


def _clean_grid() -> VoxelGrid:
    g = VoxelGrid()
    # Stepped circular pedestal base centered at (-0.5, -0.5)
    fill_cylinder(g, (-0.5, -0.5), 0, 1, 8.2, "steel_dark", axis="z")
    fill_cylinder(g, (-0.5, -0.5), 2, 2, 5.8, "chrome_dark", axis="z")
    fill_cylinder(g, (-0.5, -0.5), 3, 4, 3.2, "chrome", axis="z")

    # Central pneumatic column (z=5..22) + gas-lift lever under pan
    fill_cylinder(g, (-0.5, -0.5), 5, 21, 1.5, "pipe_steel", axis="z")
    fill_cylinder(g, (-0.5, -0.5), 11, 12, 2.2, "chrome_dark", axis="z")
    g.fill_box((1, -1, 20), (5, 0, 21), "chrome_dark")
    g.fill_box((5, -1, 20), (6, 0, 20), "bezel")

    # Circular chrome footrest ring (z=10..11) + 4 radial spokes to center collar
    fill_cylinder(g, (-0.5, -0.5), 10, 11, 7.2, "chrome", axis="z")
    # Carve inner hole leaving radial spoke bridges
    for x in range(-7, 7):
        for y in range(-7, 7):
            dist_sq = (x + 0.5) ** 2 + (y + 0.5) ** 2
            if 2.2**2 < dist_sq < 5.4**2:
                if x not in (-1, 0) and y not in (-1, 0):
                    g.clear_box((x, y, 10), (x, y, 11))
    # Recolor inner spoke arms chrome_dark for metallic contrast
    for arm_x in (-5, -4, -3, 2, 3, 4):
        g.recolor_box((arm_x, -1, 10), (arm_x, 0, 11), "chrome_dark")
    for arm_y in (-5, -4, -3, 2, 3, 4):
        g.recolor_box((-1, arm_y, 10), (0, arm_y, 11), "chrome_dark")

    # Steel under-seat mounting pan + bevelled plush vinyl cushion (top z=27 => height 28)
    fill_cylinder(g, (-0.5, -0.5), 22, 23, 7.4, "steel_dark", axis="z")
    fill_cylinder(g, (-0.5, -0.5), 24, 26, 8.6, "seat_red", axis="z")
    fill_cylinder(g, (-0.5, -0.5), 27, 27, 7.5, "seat_red", axis="z")
    # Recessed tuft button & front piping detail
    g.recolor_box((-1, -1, 27), (0, 0, 27), "wood_dark")
    return hollow_grid(g, wall_thickness=2)


def _add_worn_detail(g: VoxelGrid) -> None:
    # Duct-tape X-patch across seat top and side tear exposing white foam
    g.recolor_box((1, -6, 27), (4, 4, 27), "tape_grey")
    g.recolor_box((1, -8, 25), (4, -6, 26), "tape_grey")
    g.clear_box((-8, -4, 25), (-7, -2, 26))
    for y in range(-4, -1):
        for z in (25, 26):
            if g.get((-6, y, z)) is not None:
                g.set((-6, y, z), "shoe_white")
    g.recolor_box((-6, -6, 0), (5, -2, 1), "rust")


def build() -> list[ModelSpec]:
    return hd_variants(
        "bar_stool",
        CATEGORY,
        _clean_grid(),
        WEAR_RULES,
        add_worn_detail=_add_worn_detail,
        preview_dir=(0.85, -1.0, 0.55),
    )
