"""Mini-drone: a small flying hull with one red eye, two stubby thrusters and an emitter underneath."""

from themes.retro.templates.hd_body import CHARACTER_WEAR
from themes.retro.variants import retro_variants
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import Marker, ModelSpec, Vec3

INFO = AssetInfo("mini_drone", "station", "enemies", footprint_cells=(1, 1), rig="drone")

HALF = 7  # hull spans -7..6 on x and y
HULL_Z = (3, 11)
THRUSTER_X = (7, 10)  # the left thruster; the right one mirrors it
THRUSTER_Z = (4, 10)
# the drone faces -Y, so front is -y and left is +x


def _body() -> VoxelGrid:
    g = VoxelGrid()
    z0, z1 = HULL_Z
    g.fill_box((-HALF, -HALF, z0), (HALF - 1, HALF - 1, z1), "hull")
    g.fill_box((-HALF, -HALF, z0), (HALF - 1, HALF - 1, z0), "hull_dark")
    g.fill_box((-HALF + 2, -HALF + 2, z1), (HALF - 3, HALF - 3, z1), "hull_dark")
    # the emitter: a short dark barrel hanging under the hull, its tip on the floor line
    g.fill_box((-2, -4, 0), (1, -1, z0 - 1), "steel_dark")
    g.fill_box((-1, -4, 0), (0, -3, 0), "led_cyan")
    # a stub antenna with a red tip
    g.fill_box((3, 3, z1 + 1), (3, 3, z1 + 3), "steel")
    g.fill_box((3, 3, z1 + 4), (3, 3, z1 + 4), "led_red")
    return g


def _eye() -> VoxelGrid:
    g = VoxelGrid()
    g.fill_box((-3, -HALF - 1, 5), (2, -HALF - 1, 10), "bezel")
    g.fill_box((-2, -HALF - 2, 6), (1, -HALF - 2, 9), "eye_red")
    return g


def _thruster(sign: int) -> VoxelGrid:
    g = VoxelGrid()
    a, b = THRUSTER_X
    x0, x1 = (a, b) if sign > 0 else (-1 - b, -1 - a)
    z0, z1 = THRUSTER_Z
    g.fill_box((x0, -3, z0 + 1), (x1, 2, z1), "steel_dark")
    g.fill_box((x0, -3, z0), (x1, 2, z0), "plasma_orange")
    return g


def build_parts() -> dict[str, VoxelGrid]:
    return {"body": _body(), "eye": _eye(), "thruster_l": _thruster(1), "thruster_r": _thruster(-1)}


def build() -> list[ModelSpec]:
    pivots: dict[str, Vec3] = {
        "body": (0.0, 0.0, 7.0),
        "eye": (0.0, float(-HALF), 7.5),
        # the joints where the thrusters meet the hull
        "thruster_l": (float(HALF), 0.0, 7.0),
        "thruster_r": (float(-HALF), 0.0, 7.0),
    }
    parents: dict[str, str | None] = {"body": None, "eye": "body", "thruster_l": "body", "thruster_r": "body"}
    muzzle = Marker("muzzle", (0.0, -2.5, 0.0), parent="body")
    return retro_variants(
        INFO,
        build_parts(),
        power_variants=False,
        rules=CHARACTER_WEAR,
        pivots=pivots,
        parents=parents,
        markers=(muzzle,),
    )
