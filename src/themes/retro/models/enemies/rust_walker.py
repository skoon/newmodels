"""Rust walker: a tall decayed defence robot on the humanoid rig, long arms and heavy slamming forearms."""

from themes.retro.templates.hd_body import CHARACTER_WEAR, mirror_part
from themes.retro.variants import retro_variants
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import Marker, ModelSpec, Vec3
from voxelkit.rig import retro_humanoid_rig

INFO = AssetInfo("rust_walker", "derelict", "enemies", footprint_cells=(1, 1), rig="humanoid")

# pivots are the walker's own (about 80 voxels tall); names and parents are the humanoid rig's
PIVOTS: dict[str, Vec3] = {
    "pelvis": (0.0, 0.0, 38.0),
    "torso": (0.0, 0.0, 41.0),
    "head": (0.0, 0.0, 66.0),
    "arm_r": (-13.0, 0.0, 66.0),
    "arm_l": (13.0, 0.0, 66.0),
    "forearm_r": (-17.0, 0.0, 52.0),
    "forearm_l": (17.0, 0.0, 52.0),
    "leg_r": (-6.0, 0.0, 31.0),
    "leg_l": (6.0, 0.0, 31.0),
    "shin_r": (-6.0, 0.0, 22.0),
    "shin_l": (6.0, 0.0, 22.0),
}
PARENTS: dict[str, str | None] = {
    "pelvis": None,
    "torso": "pelvis",
    "head": "torso",
    "arm_r": "torso",
    "arm_l": "torso",
    "forearm_r": "arm_r",
    "forearm_l": "arm_l",
    "leg_r": "pelvis",
    "leg_l": "pelvis",
    "shin_r": "leg_r",
    "shin_l": "leg_l",
}
RUST_WALKER_RIG = retro_humanoid_rig(PIVOTS, height_z=80.0, hand_z=28.0, name="rust_walker")
HAND_MARKERS = (
    Marker("hand_r", (-17.0, -3.0, 30.0), parent="forearm_r"),
    Marker("hand_l", (17.0, -3.0, 30.0), parent="forearm_l"),
)


def _pelvis() -> VoxelGrid:
    g = VoxelGrid()
    g.fill_box((-9, -5, 32), (8, 4, 39), "rust_dark")
    g.fill_box((-9, -5, 38), (8, 4, 39), "dhull")
    return g


def _torso() -> VoxelGrid:
    g = VoxelGrid()
    g.fill_box((-12, -7, 40), (11, 6, 67), "rust")
    g.fill_box((-12, -7, 40), (11, 6, 42), "rust_dark")
    g.fill_box((-9, -8, 52), (8, -8, 64), "dhull")  # chest plate
    for z in (54, 57, 60):
        g.fill_box((-6, -8, z), (5, -8, z), "rust_dark")
    g.fill_box((-8, 7, 46), (7, 8, 62), "rust_dark")  # back housing
    g.fill_box((-12, -7, 64), (-9, 6, 67), "dhull")  # shoulder yokes
    g.fill_box((8, -7, 64), (11, 6, 67), "dhull")
    return g


def _head() -> VoxelGrid:
    g = VoxelGrid()
    g.fill_box((-5, -5, 68), (4, 4, 79), "dhull")
    g.fill_box((-5, -5, 78), (4, 4, 79), "rust_dark")
    g.fill_box((-5, -6, 72), (4, -6, 76), "rust_dark")  # brow shadow
    g.fill_box((-4, -6, 74), (-2, -6, 75), "eye_yellow")
    g.fill_box((1, -6, 74), (3, -6, 75), "eye_yellow")
    g.fill_box((-5, 2, 70), (4, 4, 76), "rust")
    return g


def _arm_r() -> VoxelGrid:
    g = VoxelGrid()
    g.fill_box((-19, -4, 52), (-14, 3, 68), "rust")
    g.fill_box((-20, -5, 65), (-13, 4, 68), "dhull")  # pauldron
    g.fill_box((-19, -4, 52), (-14, 3, 53), "rust_dark")
    return g


def _forearm_r() -> VoxelGrid:
    """A heavy slab, wider and deeper than the upper arm, with a blunt fist."""
    g = VoxelGrid()
    g.fill_box((-22, -6, 34), (-13, 5, 51), "rust_dark")
    g.fill_box((-22, -6, 40), (-13, -6, 51), "rust")
    g.fill_box((-22, -6, 34), (-13, 5, 37), "dhull")  # fist plate
    g.fill_box((-22, -6, 28), (-13, 5, 33), "rust")
    return g


def _leg_r() -> VoxelGrid:
    g = VoxelGrid()
    g.fill_box((-10, -4, 22), (-3, 3, 31), "rust")
    g.fill_box((-10, -4, 22), (-3, 3, 23), "rust_dark")
    return g


def _shin_r() -> VoxelGrid:
    g = VoxelGrid()
    g.fill_box((-10, -4, 7), (-3, 3, 21), "rust_dark")
    g.fill_box((-10, -5, 15), (-3, -5, 21), "dhull")  # knee plate
    g.fill_box((-11, -5, 0), (-2, 3, 6), "dhull")
    g.fill_box((-11, -9, 0), (-2, -6, 3), "rust")
    return g


def build_parts() -> dict[str, VoxelGrid]:
    right = {"arm_r": _arm_r(), "forearm_r": _forearm_r(), "leg_r": _leg_r(), "shin_r": _shin_r()}
    parts = {"pelvis": _pelvis(), "torso": _torso(), "head": _head()}
    for name, grid in right.items():
        parts[name] = grid
        parts[name[:-2] + "_l"] = mirror_part(grid)
    return parts


def build() -> list[ModelSpec]:
    parts = build_parts()
    if set(parts) != set(PIVOTS):
        raise ValueError(f"{INFO.id}: parts {sorted(parts)} do not match the humanoid rig")
    return retro_variants(
        INFO,
        parts,
        power_variants=False,
        rules=CHARACTER_WEAR,
        pivots=PIVOTS,
        parents=PARENTS,
        markers=HAND_MARKERS,
        rig=RUST_WALKER_RIG,
    )
