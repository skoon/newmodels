"""Cube sentinel (derelict): a rusting 30-voxel hull cube with one red optic on its -Y face and a thruster on each side."""

from themes.retro.templates.hd_body import CHARACTER_WEAR
from themes.retro.variants import retro_variants
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import Marker, ModelSpec, Vec3

INFO = AssetInfo("cube_sentinel", "derelict", "enemies", footprint_cells=(1, 1), rig="drone")

BODY_LO = -15  # the cube spans -15..14 on x and y
BODY_HI = 14
BODY_Z = (10, 39)
CENTRE_Z = 25  # the joint height of the thrusters and the height of the optic
THRUSTER_X = (15, 19)  # the left thruster; the right one mirrors it
THRUSTER_Y = (-4, 3)
THRUSTER_Z = (18, 31)
# the sentinel faces -Y, so its left side is +X
RUST_PATCHES: tuple[tuple[Vec3, Vec3], ...] = (
    ((-15, -15, 32), (-6, -15, 39)),  # front top-left corner
    ((6, -15, 10), (14, -15, 17)),  # front bottom-right corner
    ((-15, -2, 10), (-15, 9, 18)),  # side panel
    ((14, 4, 28), (14, 14, 39)),  # side panel
    ((-9, 5, 39), (4, 14, 39)),  # top plate
    ((-12, 14, 14), (3, 14, 30)),  # back panel
)


def _body() -> VoxelGrid:
    g = VoxelGrid()
    z0, z1 = BODY_Z
    g.fill_box((BODY_LO, BODY_LO, z0), (BODY_HI, BODY_HI, z1), "dhull")
    for lo, hi in RUST_PATCHES:
        g.fill_box(lo, hi, "rust")
    return g


def _eye() -> VoxelGrid:
    g = VoxelGrid()
    g.fill_box((-5, BODY_LO - 1, 20), (4, BODY_LO - 1, 29), "bezel")
    g.fill_box((-3, BODY_LO - 2, 22), (2, BODY_LO - 2, 27), "eye_red")
    return g


def _thruster(sign: int) -> VoxelGrid:
    g = VoxelGrid()
    a, b = THRUSTER_X
    x0, x1 = (a, b) if sign > 0 else (-1 - b, -1 - a)
    y0, y1 = THRUSTER_Y
    z0, z1 = THRUSTER_Z
    g.fill_box((x0, y0, z0 + 1), (x1, y1, z1), "steel_dark")
    g.fill_box((x0, y0, z0), (x1, y1, z0), "plasma_orange")
    return g


def build_parts() -> dict[str, VoxelGrid]:
    return {"body": _body(), "eye": _eye(), "thruster_l": _thruster(1), "thruster_r": _thruster(-1)}


def build() -> list[ModelSpec]:
    pivots: dict[str, Vec3] = {
        "body": (0.0, 0.0, float(CENTRE_Z)),
        "eye": (0.0, float(BODY_LO), float(CENTRE_Z)),
        # the joints where the thrusters meet the hull
        "thruster_l": (float(BODY_HI + 1), 0.0, float(CENTRE_Z)),
        "thruster_r": (float(BODY_LO), 0.0, float(CENTRE_Z)),
    }
    parents: dict[str, str | None] = {"body": None, "eye": "body", "thruster_l": "body", "thruster_r": "body"}
    muzzle = Marker("muzzle", (0.0, BODY_LO - 2.5, float(CENTRE_Z)), parent="eye")
    return retro_variants(
        INFO,
        build_parts(),
        power_variants=False,
        rules=CHARACTER_WEAR,
        pivots=pivots,
        parents=parents,
        markers=(muzzle,),
    )
