"""HD Holo-Table: 1 x 1 world cell (0.88 x 0.88 m). Powered.

Octagonal bridge briefing console on a fluted hull-grey column with stabilizer
fins, wide dark tactical deck with four terminal touch panels, recessed plasma
projector well, and a fully connected 3D volumetric holographic star chart
with concentric wireframe rings and celestial target markers.
"""

from hd_models.common import hd_wear_rules
from themes.scifi.hd_models.common import scifi_hd_variants
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec
from voxelkit.shapes import fill_cylinder, hollow_grid

FOOTPRINT_CELLS = (1, 1)

WEAR_RULES = hd_wear_rules(
    {
        "hull_dark": ("scuff_black", "heat_tint"),
        "hull_grey": ("scuff_black", "burn_mark"),
        "carbon_black": ("scuff_black",),
    },
    stain_count=20,
    stain_radius=(2, 3),
    chip_chance=0.02,
    dead_chance=0.14,
    chip_keys=frozenset({"hull_dark", "hull_grey"}),
)


def _trim_oct_corners(g: VoxelGrid, x0: int, x1: int, y0: int, y1: int, z0: int, z1: int, bevel: int) -> None:
    for dx in range(bevel):
        for dy in range(bevel - dx):
            g.clear_box((x0 + dx, y0 + dy, z0), (x0 + dx, y0 + dy, z1))
            g.clear_box((x1 - dx, y0 + dy, z0), (x1 - dx, y0 + dy, z1))
            g.clear_box((x0 + dx, y1 - dy, z0), (x0 + dx, y1 - dy, z1))
            g.clear_box((x1 - dx, y1 - dy, z0), (x1 - dx, y1 - dy, z1))


def _add_pedestal_and_deck(g: VoxelGrid) -> None:
    # Octagonal pedestal base (z=0..4) + central fluted pylon (z=5..13) + stabilizer fins
    g.fill_box((-12, -12, 0), (11, 11, 4), "hull_dark")
    _trim_oct_corners(g, -12, 11, -12, 11, 0, 4, 4)
    g.recolor_box((-12, -12, 0), (11, 11, 1), "carbon_black")

    fill_cylinder(g, (-0.5, -0.5), 5, 13, 6.2, "hull_grey", axis="z")
    fill_cylinder(g, (-0.5, -0.5), 9, 10, 6.5, "hazard_orange", axis="z")
    for fin in ((-1, -11, 5, 0, -7, 13), (-1, 6, 5, 0, 10, 13), (-11, -1, 5, -7, 0, 13), (6, -1, 5, 10, 0, 13)):
        g.fill_box(fin[:3], fin[3:], "hull_dark")

    # Wide octagonal tactical tabletop console (z=14..18)
    g.fill_box((-15, -15, 14), (14, 14, 18), "hull_dark")
    _trim_oct_corners(g, -15, 14, -15, 14, 14, 18, 5)
    g.recolor_box((-12, -12, 18), (11, 11, 18), "carbon_black")

    # Four angled operator touch-console banks around table perimeter
    for bx in (-6, 3):
        g.recolor_box((bx, -13, 18), (bx + 2, -12, 18), "terminal_green")
        g.recolor_box((bx, 11, 18), (bx + 2, 12, 18), "terminal_green")
    for by in (-6, 3):
        g.recolor_box((-13, by, 18), (-12, by + 2, 18), "shield_energy_blue")
        g.recolor_box((11, by, 18), (12, by + 2, 18), "shield_energy_blue")

    # Recessed circular projector pit + glowing cyan emitter lens
    g.clear_box((-6, -6, 17), (5, 5, 18))
    fill_cylinder(g, (-0.5, -0.5), 16, 16, 6.0, "hull_grey", axis="z")
    fill_cylinder(g, (-0.5, -0.5), 17, 17, 4.0, "warp_plasma_cyan", axis="z")


def _add_hologram(g: VoxelGrid) -> None:
    # Continuous central projection beam + star core (keeps entire hologram 6-connected!)
    g.fill_box((-1, -1, 18), (0, 0, 32), "warp_plasma_cyan")
    g.fill_box((-2, -2, 26), (1, 1, 29), "warp_plasma_cyan")

    # Two concentric hovering star-chart wireframe rings linked by orthogonal holo spokes
    for z, r in ((23, 8), (32, 6)):
        g.fill_box((-r, -1, z), (r - 1, 0, z), "terminal_green")
        g.fill_box((-1, -r, z), (0, r - 1, z), "terminal_green")
        g.fill_box((-r, -r, z), (r - 1, -r, z), "terminal_green")
        g.fill_box((-r, r - 1, z), (r - 1, r - 1, z), "terminal_green")
        g.fill_box((-r, -r, z), (-r, r - 1, z), "terminal_green")
        g.fill_box((r - 1, -r, z), (r - 1, r - 1, z), "terminal_green")
    # Orbital planet & threat markers directly on the holo rings
    g.fill_box((-8, -8, 24), (-7, -7, 25), "shield_energy_blue")
    g.fill_box((6, 5, 24), (7, 6, 25), "alert_strobe_red")
    g.fill_box((4, -6, 33), (5, -5, 34), "shield_energy_blue")


def _add_worn_detail(g: VoxelGrid) -> None:
    # Scorched deck edges, chipped corner plate, flickered holographic projector sector
    g.recolor_box((-12, -12, 0), (11, -8, 2), "scuff_black")
    g.recolor_box((5, -14, 15), (12, -9, 18), "burn_mark")
    g.clear_box((-10, -15, 16), (-6, -14, 18))
    for x in range(1, 9):
        for y in range(-8, 9):
            if g.get((x, y, 23)) == "terminal_green":
                g.set((x, y, 23), "terminal_green_off")


def _clean_grid() -> VoxelGrid:
    g = VoxelGrid()
    _add_pedestal_and_deck(g)
    _add_hologram(g)
    return hollow_grid(g, wall_thickness=2)


def build() -> list[ModelSpec]:
    return scifi_hd_variants(
        "holo_table",
        _clean_grid(),
        WEAR_RULES,
        add_worn_detail=_add_worn_detail,
        preview_dir=(0.8, -1.0, 0.55),
    )
