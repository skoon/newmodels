"""HD Alchemy Bench: 1 x 1 world cell (0.88 x 0.88 m). Powered.

Oak apothecary base with twin cupboard doors, 3 brass-pulled drawers & open scroll
cubby, thick dungeon-stone slab top, rear timber reagent shelf with candle flame,
glowing bulbous green & red potion flasks with brass stoppers, open arcane
grimoire on a lectern, and iron mortar.
"""

from themes.fantasy.hd_models.common import fantasy_hd_variants
from hd_models.common import hd_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec
from voxelkit.shapes import fill_cylinder, fill_sphere, hollow_grid

FOOTPRINT_CELLS = (1, 1)

WEAR_RULES = hd_wear_rules(
    {
        "oak_brown": ("dirt", "moss_stain"),
        "wood_dark": ("dirt",),
        "dungeon_stone": ("moss_stain", "stone_dark"),
        "forged_iron": ("rust",),
    },
    stain_count=24,
    stain_radius=(2, 3),
    chip_chance=0.02,
    dead_chance=0.14,
    chip_keys=frozenset({"oak_brown", "dungeon_stone"}),
)

LEFT, RIGHT = -15, 14
FRONT, BACK = -13, 12
SLAB_TOP_Z = 19


def _add_cabinet_and_slab(g: VoxelGrid) -> None:
    # Oak apothecary cabinet (z=0..16) with dark kickplate, twin cupboard doors & 3 drawers
    g.fill_box((LEFT + 1, FRONT + 1, 0), (RIGHT - 1, BACK - 1, 2), "wood_dark")
    g.fill_box((LEFT + 1, FRONT + 1, 3), (RIGHT - 1, BACK - 1, 16), "oak_brown")
    # Recessed left double doors & iron hinges
    g.recolor_box((LEFT + 2, FRONT + 1, 4), (-2, FRONT + 1, 15), "wood_dark")
    g.recolor_box((LEFT + 3, FRONT + 1, 5), (-3, FRONT + 1, 14), "oak_brown")
    g.recolor_box((-8, FRONT + 1, 5), (-7, FRONT + 1, 14), "wood_dark")
    for hz in (6, 13):
        g.fill_box((LEFT + 2, FRONT, hz), (LEFT + 3, FRONT + 1, hz + 1), "forged_iron")
    g.fill_box((-9, FRONT, 9), (-9, FRONT, 10), "aged_brass")
    g.fill_box((-6, FRONT, 9), (-6, FRONT, 10), "aged_brass")

    # Right 3 stacked drawers with brass pulls
    for dz in (4, 8, 12):
        g.recolor_box((1, FRONT + 1, dz), (RIGHT - 2, FRONT + 1, dz + 2), "timber_light")
        g.fill_box((5, FRONT, dz + 1), (8, FRONT, dz + 1), "aged_brass")

    # Thick bevelled dungeon stone work slab (z=17..19)
    g.fill_box((LEFT, FRONT, 17), (RIGHT, BACK, SLAB_TOP_Z), "dungeon_stone")
    g.recolor_box((LEFT, FRONT, 17), (RIGHT, BACK, 17), "stone_dark")


def _add_hutch_and_apparatus(g: VoxelGrid) -> None:
    # Rear oak reagent rack & small potion vials + brass candle holder (y=8..12, z=20..36)
    g.fill_box((LEFT + 1, 8, SLAB_TOP_Z + 1), (RIGHT - 1, BACK, 33), "wood_dark")
    g.clear_box((LEFT + 3, 8, 21), (RIGHT - 3, 10, 31))
    g.fill_box((LEFT + 2, 8, 26), (RIGHT - 2, BACK - 1, 27), "oak_brown")
    # Small glowing vials on back shelf
    for vx, vkey in ((-10, "potion_green"), (-6, "rune_glow_cyan"), (-2, "potion_red")):
        g.fill_box((vx, 9, 28), (vx + 1, 10, 30), vkey)
        g.set((vx, 9, 31), "aged_brass")
    # Rolled parchments on top of hutch + lit taper candle
    g.fill_box((-11, 9, 34), (-5, 11, 35), "parchment")
    g.fill_box((8, 9, 28), (10, 11, 28), "aged_brass")
    g.fill_box((9, 10, 29), (9, 10, 32), "cloth_linen")
    g.fill_box((9, 10, 33), (9, 10, 35), "torch_fire")

    # Bulbous glowing green potion alembic on left bench
    fill_sphere(g, (-9.0, -4.0, 22.5), 3.0, "potion_green")
    fill_cylinder(g, (-9.0, -4.0), 25, 27, 1.0, "potion_green", axis="z")
    g.fill_box((-10, -5, 28), (-8, -3, 28), "aged_brass")

    # Open grimoire with glowing arcane sigil on center lectern
    g.fill_box((-4, -6, SLAB_TOP_Z + 1), (3, 1, SLAB_TOP_Z + 2), "leather_brown")
    g.fill_box((-3, -5, SLAB_TOP_Z + 3), (2, 0, SLAB_TOP_Z + 3), "parchment")
    g.recolor_box((-2, -4, SLAB_TOP_Z + 3), (1, -1, SLAB_TOP_Z + 3), "arcane_glow")

    # Tall glowing red distillation flask & forged iron mortar on right
    fill_cylinder(g, (8.5, -5.5), 20, 24, 2.3, "potion_red", axis="z")
    g.fill_box((8, -6, 25), (9, -5, 27), "potion_red")
    g.fill_box((8, -6, 28), (9, -5, 28), "aged_brass")
    g.fill_box((6, 1, SLAB_TOP_Z + 1), (10, 5, SLAB_TOP_Z + 3), "forged_iron")
    g.clear_box((7, 2, SLAB_TOP_Z + 2), (9, 4, SLAB_TOP_Z + 3))


def _add_worn_detail(g: VoxelGrid) -> None:
    # Potion spill stain on stone top, chipped corner, rusted hinges, dimmed potions
    g.recolor_box((-12, -9, SLAB_TOP_Z), (-5, -6, SLAB_TOP_Z), "moss_stain")
    g.clear_box((RIGHT - 1, FRONT, SLAB_TOP_Z - 1), (RIGHT, FRONT + 2, SLAB_TOP_Z))
    g.recolor_box((LEFT + 2, FRONT, 6), (LEFT + 3, FRONT + 1, 14), "rust")
    g.recolor_box((5, -4, SLAB_TOP_Z), (10, -1, SLAB_TOP_Z), "blood_dried")
    for x in range(-12, -6):
        for z in range(20, 26):
            if g.get((x, -6, z)) == "potion_green":
                g.set((x, -6, z), "potion_green_off")


def _clean_grid() -> VoxelGrid:
    g = VoxelGrid()
    _add_cabinet_and_slab(g)
    _add_hutch_and_apparatus(g)
    return hollow_grid(g, wall_thickness=2)


def build() -> list[ModelSpec]:
    return fantasy_hd_variants(
        "alchemy_bench",
        _clean_grid(),
        WEAR_RULES,
        add_worn_detail=_add_worn_detail,
        preview_dir=(0.8, -1.0, 0.55),
    )
