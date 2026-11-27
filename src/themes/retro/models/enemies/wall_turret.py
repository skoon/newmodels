"""Wall turret: a hazard-striped wall plate, a yawing dark housing with a red sensor, twin barrels."""

from themes.retro import details
from themes.retro.conventions import HALF_CELL
from themes.retro.templates.hd_body import CHARACTER_WEAR
from themes.retro.variants import retro_variants
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import Marker, ModelSpec
from voxelkit.shapes import fill_cylinder

INFO = AssetInfo(
    "wall_turret", "station", "enemies", footprint_cells=(1, 1), rig="turret", mount="wall"
)

BACK = HALF_CELL - 1  # 31
PLATE_FRONT = BACK - 7  # 24: the plate is 8 deep
CENTRE_Z = 64
HOUSING_Y = (14, PLATE_FRONT - 1)
BARREL_X = (-5, 4)  # voxel columns of the right and left barrel; they mirror about x = 0
BARREL_Z = 62
BARREL_TIP_Y = 0


def _base() -> VoxelGrid:
    g = VoxelGrid()
    lo, hi = (-12, PLATE_FRONT, CENTRE_Z - 12), (11, BACK, CENTRE_Z + 11)
    g.fill_box(lo, hi, "hull")
    details.hazard_stripes(g, (lo[0], PLATE_FRONT, lo[2]), (hi[0], PLATE_FRONT, hi[2]))
    g.fill_box((-9, PLATE_FRONT, CENTRE_Z - 9), (8, PLATE_FRONT, CENTRE_Z + 8), "hull_dark")
    for x in (-10, 9):
        for z in (CENTRE_Z - 10, CENTRE_Z + 9):
            g.set((x, PLATE_FRONT, z), "rust_dark")
    return g


def _yaw() -> VoxelGrid:
    g = VoxelGrid()
    y0, y1 = HOUSING_Y
    g.fill_box((-8, y0, CENTRE_Z - 8), (7, y1, CENTRE_Z + 7), "hull_dark")
    g.fill_box((-8, y0, CENTRE_Z + 6), (7, y1, CENTRE_Z + 7), "hull")
    g.fill_box((-3, y0 - 1, CENTRE_Z + 2), (2, y0 - 1, CENTRE_Z + 5), "bezel")
    g.fill_box((-2, y0 - 1, CENTRE_Z + 3), (1, y0 - 1, CENTRE_Z + 4), "led_red")
    return g


def _barrels() -> VoxelGrid:
    g = VoxelGrid()
    y0 = HOUSING_Y[0] - 2
    g.fill_box((-8, y0, BARREL_Z - 3), (7, y0 + 1, BARREL_Z + 3), "hull_dark")  # mantlet
    for x in BARREL_X:
        fill_cylinder(g, (x, BARREL_Z), BARREL_TIP_Y, y0 - 1, 1.5, "steel", axis="y")
        fill_cylinder(g, (x, BARREL_Z), BARREL_TIP_Y, BARREL_TIP_Y + 1, 2.0, "steel_dark", axis="y")
    return g


def build() -> list[ModelSpec]:
    parts = {"base": _base(), "yaw": _yaw(), "barrels": _barrels()}
    housing_centre_y = (HOUSING_Y[0] + HOUSING_Y[1] + 1) / 2
    muzzles = tuple(
        Marker(name, (x + 0.5, BARREL_TIP_Y - 0.5, BARREL_Z + 0.5), parent="barrels")
        for name, x in (("muzzle_r", BARREL_X[0]), ("muzzle_l", BARREL_X[1]))
    )
    return retro_variants(
        INFO,
        parts,
        power_variants=False,
        rules=CHARACTER_WEAR,
        pivots={
            "base": (0.0, float(BACK + 1), float(CENTRE_Z)),
            "yaw": (0.0, float(PLATE_FRONT), float(CENTRE_Z)),
            "barrels": (0.0, housing_centre_y, float(BARREL_Z) + 0.5),
        },
        parents={"base": None, "yaw": "base", "barrels": "yaw"},
        markers=muzzles,
    )
