"""Fantasy HD Blacksmith Forge & Great Hearth: 3 x 2 world cells (2.64 x 1.76 m).

Stone-and-timber medieval smithy featuring a stepped stone hearth and tapered
chimney stack, an arched furnace mouth glowing with fiery coals, a pitched
timber roof overhang, a forged iron anvil on an oak stump, an iron-hooped
quenching barrel, a weapon rack, and flaming wall sconces.
"""

from hd_models.common import hd_variants, hd_wear_rules
from themes.fantasy.palette import PALETTE
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec
from voxelkit.shapes import fill_arch, fill_cylinder, fill_ramp, hollow_grid, stamp

CATEGORY = "structures"
FOOTPRINT_CELLS = (3, 2)

WEAR_RULES = hd_wear_rules(
    {
        "dungeon_stone": ("moss_stain", "dirt"),
        "stone_dark": ("dirt", "moss_stain"),
        "oak_brown": ("dirt",),
        "timber_light": ("dirt",),
        "forged_iron": ("rust",),
        "aged_iron": ("rust",),
    },
    stain_count=52,
    stain_radius=(2, 4),
    chip_chance=0.025,
    dead_chance=0.12,
    chip_keys=frozenset({"dungeon_stone", "stone_dark", "oak_brown"}),
)


def _make_anvil() -> VoxelGrid:
    """Forged iron anvil mounted on a cylindrical oak stump (18 x 14 x 28 voxels)."""
    a = VoxelGrid()
    # Heavy oak tree-stump base + iron binding band
    fill_cylinder(a, (8.5, 6.5), 0, 15, 5.5, "oak_brown", axis="z")
    fill_cylinder(a, (8.5, 6.5), 14, 15, 4.8, "timber_light", axis="z")
    fill_cylinder(a, (8.5, 6.5), 7, 8, 5.8, "aged_iron", axis="z")
    # Cast iron anvil pedestal & waist
    a.fill_box((4, 3, 16), (13, 10, 18), "aged_iron")
    a.fill_box((5, 4, 19), (12, 9, 22), "forged_iron")
    # Anvil face & tapered horn pointing -X
    a.fill_box((3, 3, 23), (15, 10, 26), "forged_iron")
    a.recolor_box((3, 3, 26), (15, 10, 26), "steel_blade")
    fill_ramp(a, (0, 5, 23), (3, 8, 26), "x", "steel_blade", ascending=True)
    # Glowing hot sword blank resting on top of the anvil
    a.fill_box((5, 6, 27), (13, 7, 27), "torch_fire")
    a.fill_box((13, 6, 27), (15, 7, 27), "forged_iron")
    return a


def _make_quench_barrel() -> VoxelGrid:
    """Iron-hooped oak water barrel (14 x 14 x 22 voxels)."""
    b = VoxelGrid()
    fill_cylinder(b, (6.5, 6.5), 0, 20, 5.8, "oak_brown", axis="z")
    for z_hoop in (3, 10, 17):
        fill_cylinder(b, (6.5, 6.5), z_hoop, z_hoop + 1, 6.1, "aged_iron", axis="z")
    # Hollow open top with water sheen
    fill_cylinder(b, (6.5, 6.5), 18, 20, 4.5, "wood_dark", axis="z")
    fill_cylinder(b, (6.5, 6.5), 18, 18, 4.4, "royal_blue", axis="z")
    return b


def _make_wall_torch() -> VoxelGrid:
    """Iron wall sconce with flaming torch (4 x 6 x 14 voxels)."""
    t = VoxelGrid()
    t.fill_box((1, 3, 0), (2, 5, 5), "aged_iron")
    t.fill_box((1, 0, 3), (2, 3, 4), "aged_iron")
    t.fill_box((1, 0, 4), (2, 1, 9), "wood_dark")
    t.fill_box((0, -1, 10), (3, 2, 13), "torch_fire")
    return t


def _add_foundation_and_hearth(g: VoxelGrid) -> None:
    # Cobblestone courtyard base plinth (x=-46..45, y=-29..30, z=0..4)
    g.fill_box((-46, -29, 0), (45, 30, 4), "dungeon_stone")
    g.recolor_box((-46, -29, 0), (45, 30, 1), "stone_dark")
    for x in range(-42, 43, 12):
        g.recolor_box((x, -29, 4), (x + 1, 30, 4), "stone_dark")
    for y in range(-24, 28, 12):
        g.recolor_box((-46, y, 4), (45, y + 1, 4), "stone_dark")

    # Massive stone hearth & forge structure on the left/center (x=-42..12, y=-6..28, z=5..62)
    g.fill_box((-42, -6, 5), (12, 28, 62), "dungeon_stone")
    # Stone quoins / corner blocks
    for z in range(6, 60, 8):
        g.recolor_box((-42, -6, z), (-38, -2, z + 3), "stone_dark")
        g.recolor_box((8, -6, z), (12, -2, z + 3), "stone_dark")

    # Tapered stone chimney hood & tall flue stack (z=63..108)
    fill_ramp(g, (-38, 0, 63), (8, 28, 82), "y", "dungeon_stone", ascending=True)
    g.fill_box((-28, 8, 76), (-2, 28, 108), "dungeon_stone")
    g.fill_box((-30, 6, 104), (0, 29, 108), "stone_dark")
    # Hollow chimney flue top with glowing embers deep inside
    g.clear_box((-24, 12, 92), (-6, 24, 108))
    g.fill_box((-24, 12, 91), (-6, 24, 91), "torch_fire")

    # Carve the deep arched furnace firebox on the front face (x=-32..2, y=-6..16, z=16..46)
    g.clear_box((-30, -6, 18), (0, 16, 46))
    fill_arch(g, (-34, -8, 18), (4, -3, 50), "x", "stone_dark", thickness=4)
    # Bed of blazing forge coals & iron grate inside the furnace mouth
    g.fill_box((-30, -4, 18), (0, 15, 21), "stone_dark")
    g.fill_box((-28, -2, 21), (-2, 13, 24), "torch_fire")
    for x in range(-25, -3, 5):
        g.fill_box((x, -4, 22), (x + 1, -2, 25), "forged_iron")
    # Raised stone hearth lip in front of coals
    g.fill_box((-34, -10, 5), (4, -6, 17), "stone_dark")
    g.recolor_box((-34, -10, 16), (4, -6, 17), "dungeon_stone")


def _add_timber_shelter_and_bellows(g: VoxelGrid) -> None:
    # Back stone workshop wall extending to the right (x=13..42, y=12..28, z=5..64)
    g.fill_box((13, 12, 5), (42, 28, 64), "dungeon_stone")
    # Arched leaded-frame window in the right stone wall
    g.clear_box((22, 12, 28), (34, 28, 52))
    fill_arch(g, (20, 11, 28), (36, 29, 54), "x", "stone_dark", thickness=2)
    g.fill_box((27, 18, 28), (29, 21, 52), "forged_iron")
    g.fill_box((22, 18, 39), (34, 21, 41), "forged_iron")

    # Heavy oak timber support posts around the open front courtyard
    for px, py in ((-42, -25), (8, -25), (39, -25), (39, 10)):
        g.fill_box((px, py, 5), (px + 3, py + 3, 62), "oak_brown")
        g.fill_box((px - 1, py - 1, 5), (px + 4, py + 4, 9), "stone_dark")
        g.fill_box((px - 1, py - 1, 59), (px + 4, py + 4, 62), "wood_dark")

    # Horizontal oak roof tie-beams
    g.fill_box((-43, -26, 61), (43, -22, 64), "oak_brown")
    g.fill_box((39, -26, 61), (43, 28, 64), "oak_brown")
    g.fill_box((-43, -26, 61), (-39, -6, 64), "oak_brown")

    # Sloped timber lean-to roof covering the workspace (x=-44..44, y=-28..28, z=64..82)
    for y in range(-28, 27):
        t = (y - (-28)) / 54.0
        z_base = 64 + round(t * 16)
        for x in range(-44, 45):
            # Leave chimney cutout around (-30..0, 6..28)
            if -31 <= x <= 1 and y >= 5:
                continue
            plank = "oak_brown" if ((x + 44) // 5) % 2 == 0 else "timber_light"
            if y % 9 == 0:
                plank = "wood_dark"
            g.fill_box((x, y, z_base), (x, y, z_base + 2), plank)


def _add_smithy_props(g: VoxelGrid) -> None:
    # Stamp anvil in front-center of the hearth
    anvil = _make_anvil()
    stamp(g, anvil, (-14, -22, 5))

    # Stamp water quenching barrel beside the anvil
    barrel = _make_quench_barrel()
    stamp(g, barrel, (14, -22, 5))

    # Timber & iron weapon rack on the right workshop floor (x=18..36, y=-4..6)
    g.fill_box((18, -2, 5), (36, 4, 7), "wood_dark")
    g.fill_box((18, 0, 7), (20, 2, 32), "oak_brown")
    g.fill_box((34, 0, 7), (36, 2, 32), "oak_brown")
    g.fill_box((18, 0, 16), (36, 2, 18), "oak_brown")
    g.fill_box((18, 0, 28), (36, 2, 30), "oak_brown")
    # Forged broadswords resting upright in the rack
    for sx in (23, 27, 31):
        g.fill_box((sx, 1, 9), (sx + 1, 1, 33), "steel_blade")
        g.fill_box((sx - 1, 1, 33), (sx + 2, 1, 34), "aged_brass")
        g.fill_box((sx, 1, 35), (sx + 1, 1, 38), "leather_brown")
        g.fill_box((sx, 1, 39), (sx + 1, 1, 40), "gold_coin")

    # Flaming wall torches mounted on the stone pillars
    torch = _make_wall_torch()
    stamp(g, torch, (-40, -11, 36))
    stamp(g, torch, (8, -11, 36))


def _add_worn_detail(g: VoxelGrid) -> None:
    # Heavy creeping moss along the base stones and timber posts
    g.recolor_box((-46, -29, 0), (-18, -12, 4), "moss")
    g.recolor_box((16, 12, 5), (42, 28, 16), "moss_stain")
    # Rust on the weapon rack blades and anvil base
    g.recolor_box((4, -6, 18), (12, -3, 35), "dirt")
    # Weathered dark roof planks
    g.recolor_box((10, -22, 65), (32, -8, 72), "wood_dark")


def _clean_forge() -> VoxelGrid:
    g = VoxelGrid()
    _add_foundation_and_hearth(g)
    _add_timber_shelter_and_bellows(g)
    _add_smithy_props(g)
    return hollow_grid(g, wall_thickness=2)


def build() -> list[ModelSpec]:
    return hd_variants(
        "blacksmith_forge",
        CATEGORY,
        _clean_forge(),
        WEAR_RULES,
        palette=PALETTE,
        add_worn_detail=_add_worn_detail,
        preview_dir=(0.75, -1.0, 0.48),
    )
