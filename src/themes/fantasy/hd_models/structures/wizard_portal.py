"""Fantasy HD Arcane Wizard Portal & Ritual Dais: 3 x 2 world cells (2.64 x 1.76 m).

Stepped stone ritual sanctuary featuring carved runic floor inlays, twin flaming
iron-and-stone braziers, fluted obelisk columns, and a monumental stone archway
housing a shimmering arcane-and-cyan dimensional gateway.
"""

from hd_models.common import hd_variants, hd_wear_rules
from themes.fantasy.palette import PALETTE
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec
from voxelkit.shapes import fill_arch, fill_cylinder, fill_ramp, fill_sphere, hollow_grid, mirror_x, stamp

CATEGORY = "structures"
FOOTPRINT_CELLS = (3, 2)

WEAR_RULES = hd_wear_rules(
    {
        "dungeon_stone": ("moss_stain", "dirt"),
        "stone_dark": ("moss_stain", "dirt"),
        "forged_iron": ("rust",),
        "aged_iron": ("rust",),
        "aged_brass": ("dirt",),
    },
    stain_count=48,
    stain_radius=(2, 4),
    chip_chance=0.025,
    dead_chance=0.12,
    chip_keys=frozenset({"dungeon_stone", "stone_dark"}),
)


def _make_brazier() -> VoxelGrid:
    """Stone pedestal & forged iron fire brazier (14 x 14 x 34 voxels)."""
    b = VoxelGrid()
    b.fill_box((2, 2, 0), (11, 11, 4), "stone_dark")
    fill_cylinder(b, (6.5, 6.5), 5, 18, 3.6, "dungeon_stone", axis="z")
    fill_cylinder(b, (6.5, 6.5), 11, 12, 4.0, "aged_brass", axis="z")
    # Forged iron fire bowl
    fill_cylinder(b, (6.5, 6.5), 19, 24, 5.5, "forged_iron", axis="z")
    fill_cylinder(b, (6.5, 6.5), 22, 23, 6.0, "aged_iron", axis="z")
    # Blazing magical fire plume
    fill_cylinder(b, (6.5, 6.5), 24, 28, 4.2, "torch_fire", axis="z")
    fill_sphere(b, (6.5, 6.5, 29.0), 3.2, "torch_fire")
    return b


def _add_symmetric_dais_and_obelisks(g: VoxelGrid) -> None:
    half = VoxelGrid()
    # Lower octagonal/stepped stone sanctuary platform (x=0..45, y=-28..29, z=0..5)
    half.fill_box((0, -28, 0), (45, 29, 5), "stone_dark")
    half.fill_box((0, -24, 6), (41, 26, 10), "dungeon_stone")
    half.recolor_box((0, -24, 10), (41, -23, 10), "stone_dark")
    half.recolor_box((40, -24, 10), (41, 26, 10), "stone_dark")

    # Grand front stone stairway rising from y=-30..-18, z=0..10
    fill_ramp(half, (0, -30, 0), (18, -18, 10), "y", "dungeon_stone", ascending=True)
    # Stepped stone balustrades flanking the stairs
    fill_ramp(half, (18, -30, 3), (22, -18, 14), "y", "stone_dark", ascending=True)

    # Outer fluted stone obelisk column (x=31..40, y=-4..8, z=11..90)
    half.fill_box((30, -5, 11), (41, 9, 18), "stone_dark")
    fill_cylinder(half, (35.5, 2.0), 19, 78, 4.8, "dungeon_stone", axis="z")
    for z_ring in (22, 42, 62, 76):
        fill_cylinder(half, (35.5, 2.0), z_ring, z_ring + 2, 5.4, "stone_dark", axis="z")
    # Vertical glowing cyan rune channel carved down the front of the obelisk
    half.fill_box((35, -3, 26), (36, -2, 72), "rune_glow_cyan")
    # Obelisk pyramidal cap + floating arcane orb
    fill_ramp(half, (31, -3, 79), (40, 7, 86), "y", "stone_dark", ascending=True)
    fill_sphere(half, (35.5, 2.0, 91.0), 3.6, "arcane_glow")

    # Stamp a flaming brazier on the front corner of the dais
    brazier = _make_brazier()
    stamp(half, brazier, (26, -24, 11))

    full = mirror_x(half, axis_x=0.0)
    stamp(g, full)


def _add_archway_and_portal(g: VoxelGrid) -> None:
    # Glowing runic circle inlaid into the stone dais floor (z=10)
    fill_cylinder(g, (-0.5, -6.0), 10, 10, 14.5, "stone_dark", axis="z")
    fill_cylinder(g, (-0.5, -6.0), 10, 10, 13.2, "rune_glow_cyan", axis="z")
    fill_cylinder(g, (-0.5, -6.0), 10, 10, 11.4, "dungeon_stone", axis="z")
    fill_cylinder(g, (-0.5, -6.0), 10, 10, 5.5, "arcane_glow", axis="z")
    fill_cylinder(g, (-0.5, -6.0), 10, 10, 3.8, "dungeon_stone", axis="z")

    # Monumental stone portal archway (x=-28..27, y=-2..12, z=11..104)
    fill_arch(g, (-28, -2, 11), (27, 12, 104), "x", "dungeon_stone", thickness=7)
    # Stepped outer stone arch molding & gold keystone
    fill_arch(g, (-30, -3, 11), (29, 13, 106), "x", "stone_dark", thickness=2)
    g.fill_box((-4, -4, 96), (3, 14, 108), "stone_dark")
    g.fill_box((-2, -4, 98), (1, -4, 106), "gold_coin")

    # Carved glowing runes along the front face of the stone arch pillars
    for side_x in (-25, 23):
        for z_rune in range(20, 76, 10):
            g.fill_box((side_x, -2, z_rune), (side_x + 1, -2, z_rune + 5), "rune_glow_cyan")
            g.fill_box((side_x - 1, -2, z_rune + 2), (side_x + 2, -2, z_rune + 3), "arcane_glow")

    # Shimmering dimensional portal curtain filling the arch opening (y=4..6)
    # Build inside box and clip to the arch interior
    for x in range(-21, 21):
        for z in range(11, 98):
            # Only fill cells that are currently empty inside the arch span
            if (x, 4, z) in g or (x, 5, z) in g or (x, 6, z) in g:
                continue
            # Check that arch walls exist to left/right or above
            dx = (x + 0.5) / 21.0
            dz = max(0.0, (z - 76.0) / 21.0)
            if dx * dx + dz * dz >= 1.02:
                continue
            ring_d = ((x + 0.5) ** 2 + ((z - 52.0) * 0.65) ** 2) ** 0.5
            if int(ring_d) % 5 in (0, 1):
                color = "rune_glow_cyan"
            elif int(ring_d) % 5 == 2:
                color = "arcane_purple"
            else:
                color = "arcane_glow"
            g.fill_box((x, 4, z), (x, 6, z), color)


def _add_worn_detail(g: VoxelGrid) -> None:
    # Overgrown moss patches climbing the lower steps, obelisk bases, and arch left side
    g.recolor_box((-45, -28, 0), (-20, 15, 10), "moss")
    g.recolor_box((-30, -3, 11), (-21, 13, 38), "moss")
    g.recolor_box((18, -24, 6), (41, 20, 16), "moss_stain")
    # Faded/cracked rune segments on left pillar
    g.recolor_box((-26, -2, 40), (-23, -2, 56), "rune_cyan_off")


def _clean_portal() -> VoxelGrid:
    g = VoxelGrid()
    _add_symmetric_dais_and_obelisks(g)
    _add_archway_and_portal(g)
    return hollow_grid(g, wall_thickness=2)


def build() -> list[ModelSpec]:
    return hd_variants(
        "wizard_portal",
        CATEGORY,
        _clean_portal(),
        WEAR_RULES,
        palette=PALETTE,
        add_worn_detail=_add_worn_detail,
        preview_dir=(0.72, -1.0, 0.46),
    )
