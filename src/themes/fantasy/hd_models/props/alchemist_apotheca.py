"""Fantasy HD Alchemist Apotheca & Distillation Hutch: 2 x 1 cells (1.76 x 0.88 m).

Ornate carved oak apothecary cabinet and workbench featuring an arched shelving
hutch, stamped glowing potion flasks, a brass alembic distillation apparatus,
an open spell grimoire with glowing runes, and flickering candles.
"""

from hd_models.common import hd_variants, hd_wear_rules
from themes.fantasy.palette import PALETTE
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec
from voxelkit.shapes import fill_arch, fill_cylinder, fill_ramp, fill_sphere, hollow_grid, stamp

CATEGORY = "props"
FOOTPRINT_CELLS = (2, 1)

WEAR_RULES = hd_wear_rules(
    {
        "oak_brown": ("dirt", "moss_stain"),
        "wood_dark": ("dirt",),
        "timber_light": ("dirt",),
        "dungeon_stone": ("moss_stain", "dirt"),
        "aged_brass": ("rust", "dirt"),
        "forged_iron": ("rust",),
    },
    stain_count=32,
    stain_radius=(2, 3),
    chip_chance=0.025,
    dead_chance=0.12,
    chip_keys=frozenset({"oak_brown", "wood_dark", "timber_light", "dungeon_stone"}),
)


def _make_potion_flask(liquid_key: str, radius: float = 2.6, height: int = 10) -> VoxelGrid:
    """Round alchemical potion bottle with brass collar & cork stopper."""
    p = VoxelGrid()
    fill_cylinder(p, (3.0, 3.0), 0, height - 4, radius, liquid_key, axis="z")
    fill_cylinder(p, (3.0, 3.0), 0, 0, radius, "silver", axis="z")
    fill_cylinder(p, (3.0, 3.0), height - 3, height - 2, 1.2, "silver", axis="z")
    fill_cylinder(p, (3.0, 3.0), height - 1, height, 1.4, "aged_brass", axis="z")
    return p


def _add_workbench_and_cabinets(g: VoxelGrid) -> None:
    # Stone floor plinth (x=-30..29, y=-14..14, z=0..2)
    g.fill_box((-30, -14, 0), (29, 14, 2), "stone_dark")
    g.recolor_box((-29, -13, 2), (28, 13, 2), "dungeon_stone")

    # Heavy oak lower apothecary counter (x=-28..27, y=-11..13, z=3..32)
    g.fill_box((-28, -11, 3), (27, 13, 32), "oak_brown")
    # Thick overhanging workbench tabletop (x=-30..29, y=-13..14, z=33..35)
    g.fill_box((-30, -13, 33), (29, 14, 35), "timber_light")
    g.recolor_box((-30, -13, 33), (29, -13, 34), "oak_brown")

    # Corner iron reinforcement brackets & recessed drawer fronts on -Y face
    for x0 in (-28, -1, 25):
        g.recolor_box((x0, -11, 3), (x0 + 2, -11, 32), "wood_dark")
    for x_col in (-23, -12, 3, 14):
        for z_row in (7, 16, 24):
            g.fill_box((x_col, -12, z_row), (x_col + 8, -11, z_row + 5), "wood_dark")
            g.recolor_box((x_col + 1, -12, z_row + 1), (x_col + 7, -12, z_row + 4), "oak_brown")
            g.fill_box((x_col + 3, -13, z_row + 2), (x_col + 5, -12, z_row + 3), "aged_brass")


def _add_arched_hutch_and_shelves(g: VoxelGrid) -> None:
    # Tall upper shelving hutch along the back half (x=-28..27, y=1..13, z=36..84)
    g.fill_box((-28, 1, 36), (27, 13, 84), "wood_dark")
    g.clear_box((-25, 1, 36), (24, 10, 76))
    # Twin carved oak arches framing the upper hutch bays
    fill_arch(g, (-28, 0, 36), (-1, 3, 82), "x", "oak_brown", thickness=3)
    fill_arch(g, (0, 0, 36), (27, 3, 82), "x", "oak_brown", thickness=3)
    # Crown cornice & brass finial accents at top of hutch (z=82..87)
    g.fill_box((-30, -1, 82), (29, 14, 86), "oak_brown")
    g.recolor_box((-30, -1, 84), (29, -1, 85), "aged_brass")

    # Interior horizontal potion shelves at z=50 and z=64
    for z_shelf in (49, 63):
        g.fill_box((-25, 2, z_shelf), (24, 10, z_shelf + 1), "timber_light")

    # Stamp rows of glowing potion flasks onto the shelves
    green_flask = _make_potion_flask("potion_green")
    red_flask = _make_potion_flask("potion_red")
    arcane_flask = _make_potion_flask("arcane_glow")
    cyan_flask = _make_potion_flask("rune_glow_cyan")

    # Lower shelf (z=51)
    stamp(g, green_flask, (-22, 3, 51))
    stamp(g, red_flask, (-14, 3, 51))
    stamp(g, arcane_flask, (-7, 3, 51))
    stamp(g, cyan_flask, (4, 3, 51))
    stamp(g, green_flask, (12, 3, 51))
    stamp(g, red_flask, (19, 3, 51))

    # Upper shelf (z=65)
    stamp(g, arcane_flask, (-20, 3, 65))
    stamp(g, cyan_flask, (-11, 3, 65))
    stamp(g, red_flask, (5, 3, 65))
    stamp(g, green_flask, (15, 3, 65))


def _add_countertop_apparatus(g: VoxelGrid) -> None:
    # Left side of counter: Brass Alembic Distiller + burner stand (x=-24..-10, y=-10..-1)
    g.fill_box((-23, -9, 36), (-13, -1, 37), "forged_iron")
    fill_cylinder(g, (-18.0, -5.0), 37, 39, 2.5, "torch_fire", axis="z")
    # Spherical boiling retort & condenser dome
    fill_sphere(g, (-18.0, -5.0, 43.0), 4.0, "aged_brass")
    fill_cylinder(g, (-18.0, -5.0), 46, 51, 1.5, "aged_brass", axis="z")
    # Condenser bridge tube leading to receiving flask
    g.fill_box((-18, -6, 50), (-10, -5, 51), "aged_brass")
    fill_cylinder(g, (-10.0, -5.5), 36, 50, 1.0, "aged_brass", axis="z")
    fill_cylinder(g, (-10.0, -5.5), 36, 42, 2.8, "potion_green", axis="z")

    # Center-right of counter: Sloped wooden book lectern & open glowing Grimoire (x=-3..13, y=-11..-2)
    fill_ramp(g, (-3, -11, 36), (13, -3, 40), "y", "wood_dark", ascending=True)
    fill_ramp(g, (-2, -10, 38), (12, -4, 42), "y", "parchment", ascending=True)
    # Spine split & glowing cyan runic script on the open pages
    g.recolor_box((4, -10, 38), (5, -4, 42), "leather_brown")
    g.recolor_box((0, -8, 39), (2, -6, 42), "rune_glow_cyan")
    g.recolor_box((7, -8, 39), (10, -6, 42), "arcane_glow")

    # Far right of counter: Cluster of tall wax candles with glowing flames
    for cx, cy, h in ((19.0, -8.0, 42), (23.0, -6.0, 45), (21.0, -3.0, 40)):
        fill_cylinder(g, (cx, cy), 36, h, 1.2, "parchment", axis="z")
        g.fill_box((int(cx), int(cy), h + 1), (int(cx) + 1, int(cy) + 1, h + 3), "torch_fire")


def _add_worn_detail(g: VoxelGrid) -> None:
    # Spilled alchemical stain & moss on the lower right cabinet and counter edge
    g.recolor_box((6, -13, 33), (18, -7, 35), "moss_stain")
    g.recolor_box((-28, -11, 3), (-12, -11, 14), "dirt")
    g.recolor_box((14, -11, 3), (27, 10, 12), "moss")
    # Dried blood / alchemical residue near the alembic
    g.recolor_box((-24, -12, 33), (-16, -8, 35), "blood_dried")


def _clean_apotheca() -> VoxelGrid:
    g = VoxelGrid()
    _add_workbench_and_cabinets(g)
    _add_arched_hutch_and_shelves(g)
    _add_countertop_apparatus(g)
    return hollow_grid(g, wall_thickness=2)


def build() -> list[ModelSpec]:
    return hd_variants(
        "alchemist_apotheca",
        CATEGORY,
        _clean_apotheca(),
        WEAR_RULES,
        palette=PALETTE,
        add_worn_detail=_add_worn_detail,
        preview_dir=(0.75, -1.0, 0.48),
    )
