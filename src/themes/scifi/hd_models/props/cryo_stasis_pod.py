"""HD Cryo-Stasis Pod: 1 x 1 world cell (0.88 x 0.88 m, ~1.54 m tall). Powered.

Octagonal base plinth with hazard chevron trim, curved white ceramic rear hull
with dorsal coolant conduits, twin front reinforcement pillars with a biometric
status panel, frosted cyan side glass framing an open front viewport showing the
glowing blue stasis column inside, and a bevelled upper cryo canopy.
"""

from hd_models.common import hd_wear_rules
from themes.scifi.hd_models.common import scifi_hd_variants
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec
from voxelkit.shapes import fill_cylinder, hollow_grid

FOOTPRINT_CELLS = (1, 1)

WEAR_RULES = hd_wear_rules(
    {
        "hull_white": ("burn_mark", "scuff_black", "heat_tint"),
        "hull_grey": ("scuff_black", "burn_mark"),
        "hull_dark": ("scuff_black", "heat_tint"),
        "hazard_yellow": ("scuff_black",),
    },
    stain_count=24,
    stain_radius=(2, 3),
    chip_chance=0.02,
    dead_chance=0.14,
    chip_keys=frozenset({"hull_white", "hull_grey"}),
)


def _add_plinth_and_shell(g: VoxelGrid) -> None:
    # Chamfered octagonal mounting plinth (z=0..4) + yellow/black caution trim
    g.fill_box((-12, -11, 0), (11, 11, 4), "hull_dark")
    for x in (-12, -11, 10, 11):
        g.clear_box((x, -11, 0), (x, -10, 4))
        g.clear_box((x, 10, 0), (x, 11, 4))
    g.recolor_box((-12, -11, 0), (11, 11, 1), "carbon_black")
    for x in range(-8, 8):
        key = "hazard_yellow" if ((x // 2) % 2 == 0) else "carbon_black"
        g.recolor_box((x, -11, 3), (x, -11, 4), key)

    # Rear pressure hull arc (y=0..11, z=5..50) + twin front pillars + top dome
    g.fill_box((-12, 0, 5), (11, 11, 50), "hull_white")
    for x in (-12, -11, 10, 11):
        g.clear_box((x, 9, 5), (x, 11, 50))
    g.recolor_box((-10, 2, 7), (9, 10, 48), "hull_grey")
    # Reinforced front structural jambs + rear coolant conduits
    g.fill_box((-12, -10, 5), (-9, 0, 50), "hull_white")
    g.fill_box((8, -10, 5), (11, 0, 50), "hull_white")
    for cx in (-4, 3):
        g.fill_box((cx, 12, 8), (cx + 1, 13, 46), "hull_grey")
        g.recolor_box((cx, 12, 24), (cx + 1, 13, 27), "hazard_orange")

    # Stepped chamfered cryo canopy cap (z=51..55)
    g.fill_box((-12, -10, 51), (11, 11, 53), "hull_white")
    g.fill_box((-10, -8, 54), (9, 9, 55), "hull_grey")


def _add_chamber_and_console(g: VoxelGrid) -> None:
    # Carve open front observation chamber (x=-8..7, y=-9..4, z=7..48)
    g.clear_box((-8, -9, 7), (7, 4, 48))
    # Lower & upper emitter pads + vivid cylindrical blue stasis energy core
    fill_cylinder(g, (-0.5, 1.5), 6, 7, 5.0, "carbon_black", axis="z")
    fill_cylinder(g, (-0.5, 1.5), 48, 49, 5.0, "carbon_black", axis="z")
    fill_cylinder(g, (-0.5, 1.5), 8, 47, 4.2, "shield_energy_blue", axis="z")

    # Frosted cyan glass framing collars & side panes (keeps center view open & glowing!)
    g.fill_box((-8, -8, 7), (7, -8, 9), "glass_cyan")
    g.fill_box((-8, -8, 46), (7, -8, 48), "glass_cyan")
    for gx in (-8, 7):
        g.fill_box((gx, -8, 10), (gx, -6, 45), "glass_cyan")

    # Biometric status console embedded into front of left pillar
    g.fill_box((-12, -11, 22), (-9, -10, 32), "hull_dark")
    g.recolor_box((-11, -11, 24), (-10, -11, 30), "terminal_green")
    g.set((-10, -11, 23), "alert_strobe_red")


def _add_worn_detail(g: VoxelGrid) -> None:
    # Thermal reentry scorching, chipped upper canopy, coolant leak & flickering stasis core
    g.recolor_box((8, -10, 12), (11, -3, 24), "burn_mark")
    g.recolor_box((-10, -11, 51), (-3, -8, 54), "radiation_stain")
    g.clear_box((4, -10, 51), (9, -8, 53))
    g.recolor_box((-6, -11, 0), (5, -9, 3), "scuff_black")
    for z in range(28, 42):
        for x in range(-4, 4):
            if g.get((x, -2, z)) == "shield_energy_blue":
                g.set((x, -2, z), "shield_energy_off")


def _clean_grid() -> VoxelGrid:
    g = VoxelGrid()
    _add_plinth_and_shell(g)
    _add_chamber_and_console(g)
    return hollow_grid(g, wall_thickness=2)


def build() -> list[ModelSpec]:
    return scifi_hd_variants(
        "cryo_stasis_pod",
        _clean_grid(),
        WEAR_RULES,
        add_worn_detail=_add_worn_detail,
        preview_dir=(0.75, -1.0, 0.45),
    )
