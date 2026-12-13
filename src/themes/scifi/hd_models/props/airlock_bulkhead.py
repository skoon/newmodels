"""HD Airlock Bulkhead: 1 x 1 world cell (0.88 x 0.88 m, ~1.54 m tall), wall-backed at y=15.

Powered heavy space station bulkhead frame with non-slip deck sill, chamfered
pressure jambs, twin-leaf white ceramic blast doors with diagonal hazard chevron
apron, 3D locking handwheel, access terminal keypad, and overhead red strobe.
"""

from hd_models.common import hd_wear_rules
from themes.scifi.hd_models.common import scifi_hd_variants
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec
from voxelkit.shapes import hollow_grid

FOOTPRINT_CELLS = (1, 1)

WEAR_RULES = hd_wear_rules(
    {
        "hull_white": ("burn_mark", "scuff_black", "heat_tint"),
        "hull_grey": ("scuff_black", "burn_mark"),
        "hull_dark": ("scuff_black", "heat_tint"),
        "hazard_orange": ("scuff_black", "burn_mark"),
    },
    stain_count=26,
    stain_radius=(2, 3),
    chip_chance=0.02,
    dead_chance=0.14,
    chip_keys=frozenset({"hull_white", "hull_grey"}),
)

LEFT, RIGHT = -15, 14
FRONT, BACK = 4, 15


def _add_frame_and_door(g: VoxelGrid) -> None:
    # Reinforced deck threshold sill + guide track (z=0..2, y=3..15)
    g.fill_box((LEFT, 3, 0), (RIGHT, BACK, 2), "carbon_black")
    g.recolor_box((-10, 8, 2), (9, 10, 2), "hull_grey")

    # Bulkhead side pillars & top armored lintel (flush to y=15 wall plane)
    g.fill_box((LEFT, FRONT, 3), (RIGHT, BACK, 55), "hull_dark")
    g.fill_box((LEFT, FRONT + 1, 3), (-10, BACK - 1, 55), "hull_grey")
    g.fill_box((9, FRONT + 1, 3), (RIGHT, BACK - 1, 55), "hull_grey")
    g.fill_box((LEFT, FRONT + 1, 46), (RIGHT, BACK - 1, 55), "hull_grey")
    # Unchipped carbon_black wall trim along y=15 so wall plane is preserved under wear
    g.recolor_box((LEFT, BACK, 3), (RIGHT, BACK, 55), "carbon_black")

    # Chamfered octagonal inner doorway gussets + recessed twin-leaf white blast door
    g.clear_box((-9, FRONT, 3), (8, 9, 45))
    for step in range(4):
        g.fill_box((-9 + step, FRONT + 1, 42 + step), (-9 + step, 10, 45), "hull_grey")
        g.fill_box((8 - step, FRONT + 1, 42 + step), (8 - step, 10, 45), "hull_grey")

    g.fill_box((-9, 10, 3), (8, 13, 45), "hull_white")
    g.recolor_box((-1, 10, 3), (0, 10, 45), "carbon_black")
    for z in (19, 34):
        g.recolor_box((-9, 10, z), (8, 10, z), "hull_grey")


def _add_hazards_and_controls(g: VoxelGrid) -> None:
    # Alternating diagonal hazard orange/black blast-door kick chevron (z=4..9)
    for x in range(-9, 9):
        for z in range(4, 10):
            stripe = ((x + z) // 3) % 2 == 0
            g.set((x, 10, z), "hazard_orange" if stripe else "carbon_black")

    # 3D yellow emergency manual airlock locking wheel centered on blast door
    g.fill_box((-3, 9, 21), (2, 9, 26), "hazard_yellow")
    g.clear_box((-3, 9, 21), (-3, 9, 21))
    g.clear_box((2, 9, 21), (2, 9, 21))
    g.clear_box((-3, 9, 26), (-3, 9, 26))
    g.clear_box((2, 9, 26), (2, 9, 26))
    g.clear_box((-1, 9, 23), (0, 9, 24))
    g.fill_box((-1, 10, 23), (0, 10, 24), "carbon_black")

    # Right jamb biometric keypad + green unlocked LED & overhead red alert strobe
    g.fill_box((10, FRONT, 21), (13, FRONT + 1, 29), "carbon_black")
    g.recolor_box((11, FRONT, 23), (12, FRONT, 27), "terminal_green")
    g.fill_box((-3, FRONT, 50), (2, FRONT + 1, 54), "carbon_black")
    g.fill_box((-2, FRONT, 51), (1, FRONT, 53), "alert_strobe_red")


def _add_worn_detail(g: VoxelGrid) -> None:
    # Plasma scorch marks across blast door, radiation stain, chipped lintel & half-dead strobe
    g.recolor_box((-7, 10, 13), (2, 10, 20), "burn_mark")
    g.recolor_box((3, 10, 27), (8, 10, 38), "heat_tint")
    g.recolor_box((LEFT, FRONT + 1, 3), (-11, FRONT + 2, 15), "radiation_stain")
    g.clear_box((-13, FRONT + 1, 53), (-8, FRONT + 2, 55))
    g.set((0, FRONT, 52), "alert_strobe_off")
    g.set((1, FRONT, 52), "alert_strobe_off")


def _clean_grid() -> VoxelGrid:
    g = VoxelGrid()
    _add_frame_and_door(g)
    _add_hazards_and_controls(g)
    return hollow_grid(g, wall_thickness=2)


def build() -> list[ModelSpec]:
    return scifi_hd_variants(
        "airlock_bulkhead",
        _clean_grid(),
        WEAR_RULES,
        add_worn_detail=_add_worn_detail,
        preview_dir=(0.75, -1.0, 0.45),
    )
