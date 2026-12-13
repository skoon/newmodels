"""HD humanoid template: an 11-part rigid skeleton about 64 voxels tall, coloured by an Outfit.

Pivots are in voxel-corner space (voxel ``x`` spans ``[x, x + 1)``), feet rest on z = 0 and the
body faces -Y, so its right side is -X. Left parts mirror the right: voxel x -> -1 - x and pivot
x -> -x. Class modules add their own gear to the grids that ``build_body`` returns.
"""

from dataclasses import dataclass
from math import sqrt

from themes.retro.variants import retro_variants
from themes.retro.wear import retro_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import Marker, ModelSpec, Vec3
from voxelkit.rig import retro_humanoid_rig
from voxelkit.variants import WearRules

_RIGHT_SKELETON: dict[str, tuple[Vec3, str | None]] = {
    "pelvis": ((0.0, 0.0, 30.0), None),
    "torso": ((0.0, 0.0, 34.0), "pelvis"),
    "head": ((0.0, 0.0, 52.0), "torso"),
    # shoulder pivots sit on the arm's inner face so they stay within the torso's bounds
    "arm_r": ((-11.0, 0.0, 50.0), "torso"),
    "forearm_r": ((-13.0, 0.0, 40.0), "arm_r"),
    "leg_r": ((-5.0, 0.0, 26.0), "pelvis"),
    "shin_r": ((-5.0, 0.0, 14.0), "leg_r"),
}


def _mirror_name(name: str | None) -> str | None:
    return name[:-2] + "_l" if name is not None and name.endswith("_r") else name


def _build_skeleton() -> dict[str, tuple[Vec3, str | None]]:
    skeleton = dict(_RIGHT_SKELETON)
    for name, ((x, y, z), parent) in _RIGHT_SKELETON.items():
        if name.endswith("_r"):
            skeleton[name[:-2] + "_l"] = ((-x, y, z), _mirror_name(parent))
    return skeleton


SKELETON: dict[str, tuple[Vec3, str | None]] = _build_skeleton()
RETRO_HUMANOID_RIG = retro_humanoid_rig(
    {name: pivot for name, (pivot, _) in SKELETON.items()},
    height_z=64.0,
    hand_z=28.0,
)

# characters wear their suits, but their helmet domes and suit lights never burn out
CHARACTER_WEAR: WearRules = retro_wear_rules(dead_chance=0.0)

HAND_MARKERS: tuple[Marker, Marker] = (
    Marker("hand_r", (-13.0, -2.0, 29.0), parent="forearm_r"),
    Marker("hand_l", (13.0, -2.0, 29.0), parent="forearm_l"),
)
DOME_MARKER = Marker("light_dome", (0.0, 0.0, 58.5), parent="head")

DOME_CENTRE = (-0.5, -0.5, 58.0)
DOME_RADIUS = 9.0
DOME_MIN_Z = 54
COLLAR_Z = (52, 53)
FACE_OPENING = ((-4, 3), (55, 62))  # x and z span of the open visor in front of the face


@dataclass(frozen=True)
class Outfit:
    suit: str
    suit_accent: str
    boots: str
    gloves: str
    dome: str
    skin: str = "skin_mid"
    hair: str = "hair_dark"


def mirror_part(grid: VoxelGrid) -> VoxelGrid:
    """The left-side copy of a right-side part grid (voxel x -> -1 - x)."""
    return VoxelGrid({(-1 - x, y, z): key for (x, y, z), key in grid.items()})


# a stocky build is deeper front to back (2 voxels in front, 1 behind), never wider, so it can't meet the arms
STOCKY_FRONT = 2
STOCKY_BACK = 1


def _depth(stocky: bool) -> tuple[int, int]:
    return (STOCKY_FRONT, STOCKY_BACK) if stocky else (0, 0)


def _pelvis(o: Outfit, stocky: bool = False) -> VoxelGrid:
    front, back = _depth(stocky)
    g = VoxelGrid()
    g.fill_box((-8, -5 - front, 26), (7, 4 + back, 33), o.suit)
    g.fill_box((-8, -5 - front, 32), (7, 4 + back, 33), o.suit_accent)
    return g


def _torso(o: Outfit, stocky: bool = False) -> VoxelGrid:
    front, back = _depth(stocky)
    g = VoxelGrid()
    g.fill_box((-10, -6 - front, 34), (9, 5 + back, 51), o.suit)
    g.fill_box((-10, -6 - front, 34), (9, 5 + back, 35), o.suit_accent)
    g.fill_box((-4, -4, 50), (3, 3, 51), o.suit_accent)
    return g


def _head(o: Outfit) -> VoxelGrid:
    g = VoxelGrid()
    g.fill_box((-5, -5, 52), (4, 4, 63), o.skin)
    g.fill_box((-5, -5, 62), (4, 4, 63), o.hair)
    g.fill_box((-5, 2, 55), (4, 4, 61), o.hair)
    for x in (-3, 2):
        g.set((x, -5, 58), o.hair)
    g.fill_box((-1, -5, 55), (0, -5, 55), "skin_dark")
    return g


def _arm_r(o: Outfit) -> VoxelGrid:
    g = VoxelGrid()
    g.fill_box((-15, -3, 40), (-11, 2, 51), o.suit)
    g.fill_box((-15, -3, 49), (-11, 2, 51), o.suit_accent)
    return g


def _forearm_r(o: Outfit) -> VoxelGrid:
    g = VoxelGrid()
    g.fill_box((-15, -3, 31), (-11, 2, 39), o.suit)
    g.fill_box((-15, -3, 31), (-11, 2, 32), o.suit_accent)
    g.fill_box((-15, -3, 28), (-11, 2, 30), o.gloves)
    return g


def _leg_r(o: Outfit) -> VoxelGrid:
    g = VoxelGrid()
    g.fill_box((-8, -4, 14), (-2, 3, 25), o.suit)
    return g


def _shin_r(o: Outfit) -> VoxelGrid:
    g = VoxelGrid()
    g.fill_box((-8, -4, 6), (-2, 3, 13), o.suit)
    g.fill_box((-8, -4, 0), (-2, 3, 5), o.boots)
    g.fill_box((-8, -8, 0), (-2, -5, 2), o.boots)
    return g


def build_body(outfit: Outfit, stocky: bool = False) -> dict[str, VoxelGrid]:
    """Base body grids keyed by skeleton part name; ``stocky`` deepens the torso and pelvis."""
    right = {
        "arm_r": _arm_r(outfit),
        "forearm_r": _forearm_r(outfit),
        "leg_r": _leg_r(outfit),
        "shin_r": _shin_r(outfit),
    }
    body = {"pelvis": _pelvis(outfit, stocky), "torso": _torso(outfit, stocky), "head": _head(outfit)}
    for name, grid in right.items():
        body[name] = grid
        body[name[:-2] + "_l"] = mirror_part(grid)
    return body


def _dome_distance(x: int, y: int, z: int) -> float:
    cx, cy, cz = DOME_CENTRE
    return sqrt((x - cx) ** 2 + (y - cy) ** 2 + (z - cz) ** 2)


def add_dome_helmet(head: VoxelGrid, dome_key: str, collar_key: str) -> None:
    """A glowing bubble helmet around the head, open over the face, on a collar ring."""
    r = int(DOME_RADIUS) + 1
    (fx0, fx1), (fz0, fz1) = FACE_OPENING
    for x in range(-r, r):
        for y in range(-r, r):
            for z in range(DOME_MIN_Z, int(DOME_CENTRE[2]) + r):
                if (x, y, z) in head or _dome_distance(x, y, z) > DOME_RADIUS:
                    continue
                if fx0 <= x <= fx1 and fz0 <= z <= fz1 and y < -5:
                    continue
                head.set((x, y, z), dome_key)
    for x in range(-r, r):
        for y in range(-r, r):
            planar = sqrt((x - DOME_CENTRE[0]) ** 2 + (y - DOME_CENTRE[1]) ** 2)
            if planar <= DOME_RADIUS - 0.5:
                for z in COLLAR_Z:
                    if (x, y, z) not in head:
                        head.set((x, y, z), collar_key)


def humanoid_variants(
    info: AssetInfo,
    parts: dict[str, VoxelGrid],
    *,
    wear: WearRules,
    markers: tuple[Marker, ...] = (),
) -> list[ModelSpec]:
    """Clean and worn variants with the HD skeleton's pivots, parents and hand markers."""
    if set(parts) != set(SKELETON):
        raise ValueError(f"{info.id}: parts {sorted(parts)} do not match the HD skeleton")
    return retro_variants(
        info,
        parts,
        power_variants=False,
        rules=wear,
        pivots={name: pivot for name, (pivot, _) in SKELETON.items()},
        parents={name: parent for name, (_, parent) in SKELETON.items()},
        markers=HAND_MARKERS + markers,
        rig=RETRO_HUMANOID_RIG,
    )
