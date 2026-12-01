"""Alien template: a tall, lanky biped about 28, 64 or 112 voxels tall, after the Spitter reference design.

Green muscle under bronze bone plates (shoulders, rib cage, hips, shins), long arms with three-clawed hands, two small
bone-scythe arms on the chest, backward-bending legs with clawed feet, an elongated crested head with white eyes, green
spines down the back and four glowing yellow cheek sacs.

The design is written once in voxels at its tallest size (112) and sampled at the requested height, so the same
silhouette serves every size. Pivots are in voxel-corner space, feet rest on z = 0 and the body faces -Y, so its right
side is -X. Left parts are exact mirrors of the right: voxel x -> -1 - x and pivot x -> -x.
"""

from collections.abc import Callable
from dataclasses import replace
from math import ceil, floor, sin, pi

from themes.retro.templates.hd_body import CHARACTER_WEAR, mirror_part
from themes.retro.variants import retro_variants
from voxelkit.grid import Coord, VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import Marker, ModelSpec, Vec3
from voxelkit.variants import WearRules

ALIEN_PARTS: tuple[str, ...] = (
    "pelvis", "torso", "head", "sac",
    "arm_r", "arm_l", "forearm_r", "forearm_l", "scythe_r", "scythe_l",
    "leg_r", "leg_l", "shin_r", "shin_l", "foot_r", "foot_l",
)
ALIEN_HEIGHTS: tuple[int, ...] = (28, 64, 112)
DESIGN_HEIGHT = 112
MIN_RADIUS = 0.75  # a limb never thins below about a voxel and a half, so the small sizes stay connected

# design-space pivots (voxels at 112 tall) of the centre line and of the right side; the left side mirrors them
_CENTRE_SKELETON: dict[str, tuple[Vec3, str | None]] = {
    "pelvis": ((0.0, 0.0, 60.0), None),
    "torso": ((0.0, 0.0, 66.0), "pelvis"),
    "head": ((0.0, -4.5, 97.0), "torso"),
    "sac": ((0.0, -9.5, 100.0), "head"),
}
_RIGHT_SKELETON: dict[str, tuple[Vec3, str | None]] = {
    "arm_r": ((-11.5, 0.0, 89.5), "torso"),
    "forearm_r": ((-21.0, 2.5, 66.0), "arm_r"),
    "scythe_r": ((-7.0, -4.5, 88.0), "torso"),
    "leg_r": ((-7.0, 0.0, 59.0), "pelvis"),
    "shin_r": ((-11.5, -5.0, 35.0), "leg_r"),  # the knee, in front of the ankle
    "foot_r": ((-13.0, 5.0, 9.0), "shin_r"),
}

Key = str | Callable[[Vec3, float], str]


def _scale(height: int) -> float:
    if height not in ALIEN_HEIGHTS:
        raise ValueError(f"alien height must be one of {ALIEN_HEIGHTS}, got {height}")
    return height / DESIGN_HEIGHT


def _mirror_name(name: str | None) -> str | None:
    return name[:-2] + "_l" if name is not None and name.endswith("_r") else name


def alien_skeleton(height: int) -> dict[str, tuple[Vec3, str | None]]:
    """Pivot and parent of every part, in the voxel space of a ``height`` voxel tall alien."""
    s = _scale(height)
    skeleton: dict[str, tuple[Vec3, str | None]] = {}
    for name, ((x, y, z), parent) in _CENTRE_SKELETON.items():
        skeleton[name] = ((x * s, y * s, z * s), parent)
    for name, ((x, y, z), parent) in _RIGHT_SKELETON.items():
        skeleton[name] = ((x * s, y * s, z * s), parent)
        skeleton[name[:-2] + "_l"] = ((-x * s, y * s, z * s), _mirror_name(parent))
    return {name: skeleton[name] for name in ALIEN_PARTS}


class _Sculpt:
    """Rasterises shapes given in design voxels at the sampling scale, one owner per voxel (first part wins)."""

    def __init__(self, scale: float) -> None:
        self.s = scale
        self.grids: dict[str, VoxelGrid] = {name: VoxelGrid() for name in ALIEN_PARTS}
        self._owner: dict[Coord, str] = {}

    def put(self, part: str, pos: Coord, key: str) -> None:
        if pos[2] < 0 or self._owner.setdefault(pos, part) != part:
            return
        self.grids[part].set(pos, key)

    def _radius(self, r: float) -> float:
        return max(r * self.s, MIN_RADIUS)

    def capsule(self, part: str, a: Vec3, b: Vec3, ra: float, rb: float, key: Key) -> None:
        """A tapered capsule from ``a`` to ``b``; a callable key gets the voxel's offset from the axis and t."""
        s = self.s
        a, b = tuple(c * s for c in a), tuple(c * s for c in b)
        ra, rb = self._radius(ra), self._radius(rb)
        ab = tuple(b[i] - a[i] for i in range(3))
        length2 = sum(c * c for c in ab) or 1e-9
        reach = max(ra, rb)
        lo = [floor(min(a[i], b[i]) - reach) for i in range(3)]
        hi = [ceil(max(a[i], b[i]) + reach) for i in range(3)]
        for x in range(lo[0], hi[0] + 1):
            for y in range(lo[1], hi[1] + 1):
                for z in range(lo[2], hi[2] + 1):
                    p = (x + 0.5, y + 0.5, z + 0.5)
                    t = max(0.0, min(1.0, sum((p[i] - a[i]) * ab[i] for i in range(3)) / length2))
                    off = tuple(p[i] - (a[i] + ab[i] * t) for i in range(3))
                    if sum(c * c for c in off) <= (ra + (rb - ra) * t) ** 2:
                        self.put(part, (x, y, z), key if isinstance(key, str) else key(off, t))

    def ellipsoid(self, part: str, centre: Vec3, radii: Vec3, key: Key) -> None:
        """An ellipsoid; a callable key gets the voxel's offset normalised by the radii and 0."""
        s = self.s
        c = tuple(v * s for v in centre)
        r = tuple(max(v * s, MIN_RADIUS) for v in radii)
        lo = [floor(c[i] - r[i]) for i in range(3)]
        hi = [ceil(c[i] + r[i]) for i in range(3)]
        for x in range(lo[0], hi[0] + 1):
            for y in range(lo[1], hi[1] + 1):
                for z in range(lo[2], hi[2] + 1):
                    n = tuple(((x, y, z)[i] + 0.5 - c[i]) / r[i] for i in range(3))
                    if sum(v * v for v in n) <= 1.0:
                        self.put(part, (x, y, z), key if isinstance(key, str) else key(n, 0.0))

    def loft(self, part: str, rings: list[tuple[float, float, float, float]], key: Callable[[float, float, float, float], str]) -> None:
        """Stack elliptical slices through ``(z, rx, ry, cy)`` rings; ``key(u, nx, ny, z)`` colours each voxel."""
        s = self.s
        z_lo, z_hi = rings[0][0], rings[-1][0]
        for z in range(ceil(z_lo * s - 0.5), ceil(z_hi * s - 0.5)):
            dz = (z + 0.5) / s
            rx, ry, cy = _ring(rings, dz)
            for x in range(floor(-rx * s) - 1, ceil(rx * s) + 1):
                for y in range(floor((cy - ry) * s) - 1, ceil((cy + ry) * s) + 1):
                    u, v = (x + 0.5) / s, (y + 0.5) / s - cy
                    if (u / rx) ** 2 + (v / ry) ** 2 <= 1.0:
                        self.put(part, (x, y, z), key(u, u / rx, v / ry, dz))


def _ring(rings: list[tuple[float, float, float, float]], z: float) -> tuple[float, float, float]:
    for (z0, rx0, ry0, cy0), (z1, rx1, ry1, cy1) in zip(rings, rings[1:]):
        if z0 <= z <= z1:
            t = (z - z0) / (z1 - z0)
            return rx0 + (rx1 - rx0) * t, ry0 + (ry1 - ry0) * t, cy0 + (cy1 - cy0) * t
    raise ValueError(f"z {z} outside the loft")


GREEN, BONE, DARK = "alien_green", "alien_bone", "alien_dark"

_PELVIS_RINGS = [(54.0, 3.5, 3.5, 0.0), (57.0, 6.5, 5.0, 0.0), (61.0, 7.5, 5.5, 0.0), (66.0, 5.0, 4.6, 0.0)]
_TORSO_RINGS = [
    (66.0, 4.5, 4.0, 0.0), (70.0, 4.5, 4.2, 0.0), (74.0, 7.0, 5.4, 0.0), (78.0, 9.5, 6.6, 0.0),
    (89.0, 10.0, 6.6, 0.0), (92.0, 8.0, 5.2, 0.0), (94.0, 4.2, 3.8, -0.5),
]
RIB_ZS = (76.0, 91.0)


def _pelvis(sc: _Sculpt) -> None:
    def key(u: float, nx: float, ny: float, z: float) -> str:
        if abs(nx) > 0.62:
            return BONE  # hip plates
        if ny < -0.45 and abs(u) < 4.5 and z < 59.5:
            return BONE  # the front V of the girdle
        return GREEN

    sc.loft("pelvis", _PELVIS_RINGS, key)


def _torso(sc: _Sculpt) -> None:
    s = sc.s
    period = max(2, round(3 * s))
    rib_rows = {z for z in range(floor(RIB_ZS[0] * s), ceil(RIB_ZS[1] * s)) if (z - floor(RIB_ZS[0] * s)) % period == 0}

    def key(u: float, nx: float, ny: float, z: float) -> str:
        r2 = nx * nx + ny * ny
        zi = floor(z * s)
        if ny < 0.2 and r2 > 0.55 and RIB_ZS[0] <= z < RIB_ZS[1] and zi in rib_rows:
            return BONE
        if abs(u) <= 1.3 and ny < -0.45 and r2 > 0.4 and 74.0 <= z < RIB_ZS[1]:
            return BONE  # sternum
        if ny < -0.1 and r2 > 0.5 and 89.0 <= z < 91.0:
            return BONE  # collar
        return GREEN

    sc.loft("torso", _TORSO_RINGS, key)
    sc.capsule("torso", (0.0, -0.5, 91.0), (0.0, -5.0, 96.0), 3.8, 2.8, GREEN)
    for side in (-1, 1):  # shoulder plates sweeping up and back
        sc.ellipsoid("torso", (side * 12.0, 1.5, 92.5), (5.8, 5.6, 3.2), BONE)
    for z in (73.0, 78.0, 83.0, 88.0):  # spines down the back
        _, ry, _ = _ring(_TORSO_RINGS, z)
        sc.capsule("torso", (0.0, ry * 0.8, z), (0.0, ry + 5.5, z + 4.5), 1.8, 0.4, "growth")
    for side in (-1, 1):
        sc.capsule("torso", (side * 6.0, 3.5, 90.5), (side * 8.0, 9.5, 97.5), 1.8, 0.4, "growth")
        sc.capsule("torso", (side * 9.0, 3.0, 88.5), (side * 12.5, 8.0, 94.0), 1.6, 0.4, "growth")


def _head(sc: _Sculpt) -> None:
    sc.ellipsoid("head", (0.0, -1.0, 104.5), (5.5, 9.5, 5.8), GREEN)
    sc.capsule("head", (0.0, -6.5, 103.0), (0.0, -12.5, 100.8), 3.6, 2.4, GREEN)  # snout
    sc.capsule("head", (0.0, -5.5, 100.0), (0.0, -11.5, 99.3), 2.7, 1.8, GREEN)  # jaw
    sc.capsule("head", (0.0, -4.5, 108.5), (0.0, 11.0, 111.2), 2.4, 0.8, BONE)  # the crest, swept back
    grid, s = sc.grids["head"], sc.s
    front: dict[tuple[int, int], int] = {}
    for x, y, z in (p for p, _ in grid.items()):
        front[(x, z)] = min(front.get((x, z), y), y)

    def paint(x: int, z: int, key: str) -> None:
        if (x, z) in front:
            grid.set((x, front[(x, z)], z), key)

    eye_z = floor(105.2 * s)
    width, height = max(1, round(2.6 * s)), max(1, round(1.6 * s))
    for side in (-1, 1):
        x_inner = floor(2.4 * s) if side > 0 else -1 - floor(2.4 * s)
        for i in range(width):
            for j in range(height):
                paint(x_inner + side * i, eye_z + j, "eye_white")
    mouth_z = floor(100.5 * s)
    for x in range(-max(1, round(1.8 * s)), max(1, round(1.8 * s))):
        paint(x, mouth_z, DARK)


def _sac(sc: _Sculpt) -> None:
    for side in (-1, 1):
        sc.ellipsoid("sac", (side * 6.2, -10.5, 101.0), (2.8, 2.8, 2.8), "sac_yellow")
        sc.ellipsoid("sac", (side * 5.4, -7.5, 97.4), (2.5, 2.5, 2.5), "sac_yellow")


def _arm(sc: _Sculpt) -> None:
    sc.capsule("arm_r", (-11.5, 0.0, 89.5), (-21.0, 2.5, 66.0), 3.6, 2.9, GREEN)


def _forearm(sc: _Sculpt) -> None:
    def key(off: Vec3, t: float) -> str:
        return BONE if off[0] < -0.5 and t > 0.1 else GREEN  # the bronze outer edge

    sc.capsule("forearm_r", (-21.0, 2.5, 66.0), (-18.5, -3.0, 43.0), 2.9, 2.0, key)
    sc.ellipsoid("forearm_r", (-18.5, -3.5, 41.0), (2.4, 2.0, 3.0), GREEN)
    for dx in (-2.8, 0.0, 2.8):
        x = -18.5 + dx
        sc.capsule("forearm_r", (x, -3.5, 39.5), (x + dx * 0.15, -6.0, 35.0), 1.1, 0.9, GREEN)
        sc.capsule("forearm_r", (x + dx * 0.15, -6.0, 35.0), (x + dx * 0.2, -10.0, 30.5), 0.9, 0.3, BONE)


def _scythe(sc: _Sculpt, length: int) -> None:
    px, py, pz = (c * sc.s for c in _RIGHT_SKELETON["scythe_r"][0])
    steps = 8

    def point(t: float) -> Vec3:
        return (px - 0.22 * length * sin(pi * t) + 0.12 * length * t**3, py - 0.28 * length * sin(pi * t), pz - length * t)

    for i in range(steps):
        a, b = point(i / steps), point((i + 1) / steps)
        key = GREEN if i / steps < 0.25 else BONE
        sc.capsule("scythe_r", tuple(c / sc.s for c in a), tuple(c / sc.s for c in b), 2.4 * (1 - i / steps) + 0.4, 2.4 * (1 - (i + 1) / steps) + 0.4, key)


def _leg(sc: _Sculpt) -> None:
    s = sc.s

    def key(off: Vec3, t: float) -> str:
        return BONE if off[0] < -0.5 * (4.4 - t) * s and t < 0.85 else GREEN  # the bronze outer thigh

    sc.capsule("leg_r", (-7.0, 0.5, 59.5), (-11.5, -5.0, 35.0), 4.4, 3.4, key)


def _shin(sc: _Sculpt) -> None:
    def key(off: Vec3, t: float) -> str:
        return BONE if off[1] < 0.0 else GREEN  # a bronze plate down the front of the shin

    sc.capsule("shin_r", (-11.5, -5.0, 35.0), (-12.2, -0.5, 22.0), 3.4, 2.9, key)
    sc.capsule("shin_r", (-12.2, -0.5, 22.0), (-13.0, 5.0, 9.0), 2.9, 1.9, key)
    sc.ellipsoid("shin_r", (-11.5, -7.5, 36.0), (2.8, 3.4, 4.8), BONE)  # the knee plate


def _foot(sc: _Sculpt) -> None:
    sc.capsule("foot_r", (-13.0, 5.0, 9.0), (-13.0, 4.5, 3.0), 2.6, 2.8, GREEN)
    sc.capsule("foot_r", (-13.0, 4.5, 2.6), (-13.0, -3.0, 2.0), 2.2, 2.2, GREEN)
    sc.capsule("foot_r", (-13.0, 7.0, 4.0), (-13.0, 10.0, 0.5), 1.1, 0.4, BONE)  # heel spur
    for dx in (-3.0, 0.0, 3.0):
        x = -13.0 + dx
        sc.capsule("foot_r", (-13.0 + dx * 0.5, -3.0, 2.0), (x, -9.0, 1.5), 1.6, 1.3, GREEN)
        sc.capsule("foot_r", (x, -9.0, 1.5), (x, -13.5, 0.4), 1.2, 0.4, BONE)


def build_alien(height: int, *, scythe_length: int) -> dict[str, VoxelGrid]:
    """The alien's part grids keyed by ``ALIEN_PARTS``; ``scythe_length`` is the chest blades' length in voxels."""
    s = _scale(height)
    if scythe_length < 1:
        raise ValueError(f"scythe_length must be at least 1, got {scythe_length}")
    sc = _Sculpt(s)
    _pelvis(sc)
    _torso(sc)
    _head(sc)
    _sac(sc)
    _arm(sc)
    _forearm(sc)
    _scythe(sc, scythe_length)
    _leg(sc)
    _shin(sc)
    _foot(sc)
    parts = dict(sc.grids)
    taken = {pos for grid in parts.values() for pos, _ in grid.items()}
    for name in [n for n in ALIEN_PARTS if n.endswith("_r")]:
        mirrored = mirror_part(parts[name])
        clash = [pos for pos, _ in mirrored.items() if pos in taken]
        if clash:
            raise ValueError(f"{name}: its mirror overlaps other parts at {clash[:3]}")
        parts[name[:-2] + "_l"] = mirrored
    return {name: parts[name] for name in ALIEN_PARTS}


# characters keep their lights lit; the alien's green flesh and bone take the same grime as the suits do
ALIEN_WEAR: WearRules = replace(
    CHARACTER_WEAR,
    stain_map={
        **CHARACTER_WEAR.stain_map,
        GREEN: (DARK,),
        BONE: (DARK, "rust_dark"),
        "growth": (DARK,),
    },
)


ALIEN_MARKER_NAMES: tuple[str, ...] = ("muzzle", "light_sacs")


def alien_markers(height: int, names: tuple[str, ...] = ALIEN_MARKER_NAMES) -> tuple[Marker, ...]:
    """The mouth's front (for spit) and the middle of the cheek sacs (for their glow), limited to ``names``."""
    s = _scale(height)
    unknown = set(names) - set(ALIEN_MARKER_NAMES)
    if unknown:
        raise ValueError(f"unknown alien markers {sorted(unknown)}; expected some of {ALIEN_MARKER_NAMES}")
    available = {
        "muzzle": Marker("muzzle", (0.0, -14.5 * s, 100.8 * s), parent="head"),
        "light_sacs": Marker("light_sacs", (0.0, -9.0 * s, 100.0 * s), parent="sac"),
    }
    return tuple(available[name] for name in names)


def alien_variants(
    info: AssetInfo,
    parts: dict[str, VoxelGrid],
    *,
    height: int,
    wear: WearRules = ALIEN_WEAR,
    marker_names: tuple[str, ...] = ALIEN_MARKER_NAMES,
    markers: tuple[Marker, ...] = (),
) -> list[ModelSpec]:
    """Clean and worn variants with the alien skeleton's pivots and parents and the ``marker_names`` markers."""
    if set(parts) != set(ALIEN_PARTS):
        raise ValueError(f"{info.id}: parts {sorted(parts)} do not match the alien skeleton")
    skeleton = alien_skeleton(height)
    return retro_variants(
        info,
        parts,
        power_variants=False,
        rules=wear,
        pivots={name: pivot for name, (pivot, _) in skeleton.items()},
        parents={name: parent for name, (_, parent) in skeleton.items()},
        markers=alien_markers(height, marker_names) + markers,
    )
