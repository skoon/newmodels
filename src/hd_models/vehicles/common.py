"""Shared HD vehicle components: chamfered alloy wheels, arched wells, and variant assembly."""

from collections.abc import Callable, Mapping
from math import isqrt

from hd_models.common import HD_WEAR_SEED, hd_variants, hd_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec, Vec3
from voxelkit.palette import PALETTE, PaletteEntry
from voxelkit.variants import WearRules

CATEGORY = "vehicles"
BODY = "body"

TYRE = "boot_black"
HUB = "chrome"
HUB_DARK = "chrome_dark"
GLASS = "vend_glass"
HEADLIGHT = "neon_yellow"
TAILLIGHT = "laser_red"
TRIM = "chrome"
BUMPER = "chrome_dark"

WheelPart = tuple[str, VoxelGrid, Vec3]


def hd_wheel(
    g: VoxelGrid,
    x0: int,
    axle_y: int,
    radius: int,
    width: int = 8,
    *,
    tyre: str = TYRE,
    hub: str = HUB,
    hub_dark: str = HUB_DARK,
) -> None:
    """Sculpt a chamfered 2x tyre with recessed wheel dish, brake rotor, and 4-spoke alloy hub."""
    x1 = x0 + width - 1
    shoulder_r = max(1, radius - 1)
    dish_r_sq = (radius // 2) ** 2 + 2

    # Solid inner tread width (x0+1..x1-1) + chamfered outer shoulders (x0, x1)
    for dz in range(-radius, radius + 1):
        half = isqrt(radius * radius - dz * dz)
        g.fill_box(
            (x0 + 1, axle_y - half, radius + dz),
            (x1 - 1, axle_y + half, radius + dz),
            tyre,
        )
        if abs(dz) <= shoulder_r:
            sh = isqrt(shoulder_r * shoulder_r - dz * dz)
            for face in (x0, x1):
                g.fill_box((face, axle_y - sh, radius + dz), (face, axle_y + sh, radius + dz), tyre)

    # Recessed wheel dish + inner dark brake rotor + chrome 4-spoke alloy hub
    dish_lim = isqrt(dish_r_sq)
    for face, inner in ((x0, x0 + 1), (x1, x1 - 1)):
        for dy in range(-dish_lim, dish_lim + 1):
            for dz in range(-dish_lim, dish_lim + 1):
                if dy * dy + dz * dz <= dish_r_sq:
                    pos_face = (face, axle_y + dy, radius + dz)
                    pos_inner = (inner, axle_y + dy, radius + dz)
                    g.set(pos_inner, hub_dark)
                    # Spokes along cardinal axes + 3x3 center hub cap
                    if (abs(dy) <= 1 and abs(dz) <= 1) or dy == 0 or dz == 0:
                        g.set(pos_face, hub)
                    else:
                        g.remove(pos_face)
        g.set((face, axle_y, radius), hub_dark)


def arched_wheel_well(
    body: VoxelGrid,
    x0: int,
    x1: int,
    axle_y: int,
    radius: int,
    *,
    clearance: int = 2,
) -> None:
    """Carve a rounded wheel-well arch out of `body` so tyres never overlap."""
    arch_r = radius + clearance
    arch_r_sq = arch_r * arch_r
    for dy in range(-arch_r, arch_r + 1):
        for dz in range(-radius, arch_r + 1):
            z = radius + dz
            if z < 0:
                continue
            if dz <= 0 or dy * dy + dz * dz <= arch_r_sq:
                body.clear_box((x0, axle_y + dy, z), (x1, axle_y + dy, z))


def add_fender_flare(
    body: VoxelGrid,
    outer_x: int,
    axle_y: int,
    radius: int,
    *,
    clearance: int = 2,
    key: str = "steel_dark",
) -> None:
    """Add a 1-voxel proud curved arch flare outside the upper rim of a wheel well."""
    inner_r_sq = (radius + clearance) ** 2
    outer_r = radius + clearance + 2
    outer_r_sq = outer_r * outer_r
    for dy in range(-outer_r, outer_r + 1):
        for dz in range(-1, outer_r + 1):
            d2 = dy * dy + dz * dz
            if inner_r_sq < d2 <= outer_r_sq:
                body.set((outer_x, axle_y + dy, radius + dz), key)


def build_hd_wheels(
    body: VoxelGrid,
    x_ranges: tuple[tuple[int, int], ...],
    axles: tuple[int, ...],
    radius: int,
    width: int = 8,
    *,
    axle_names: tuple[str, ...] | None = None,
    clearance: int = 2,
) -> list[WheelPart]:
    """Carve arched wheel wells into `body` and build axle-pivoted HD wheel parts."""
    labels = axle_names or tuple(str(index + 1) for index in range(len(axles)))
    for axle in axles:
        for x0, x1 in x_ranges:
            arched_wheel_well(body, x0 - 1, x1 + 1, axle, radius, clearance=clearance)

    parts: list[WheelPart] = []
    sides = ("L", "R") if len(x_ranges) == 2 else ("",)
    for axle, label in zip(axles, labels):
        for side, (x0, _) in zip(sides, x_ranges):
            tyre = VoxelGrid()
            hd_wheel(tyre, x0, axle, radius, width)
            lo, hi = tyre.bounds()
            pivot = tuple((lo[axis] + hi[axis] + 1) / 2 for axis in range(3))
            parts.append((f"wheel_{label}{side}", tyre, pivot))
    return parts


def hd_vehicle_variants(
    name: str,
    grids: dict[str, VoxelGrid],
    pivots: dict[str, Vec3],
    rules: WearRules,
    add_worn_detail: Callable[[VoxelGrid], None] | None = None,
    *,
    palette: Mapping[str, PaletteEntry] = PALETTE,
    preview_dir: Vec3 = (0.85, -1.0, 0.5),
    seed: int = HD_WEAR_SEED,
) -> list[ModelSpec]:
    """Expand an HD vehicle into greedy-meshed clean/worn x on/off variants."""
    parents = {part_name: None if part_name == BODY else BODY for part_name in grids}
    return hd_variants(
        name,
        CATEGORY,
        grids,
        rules,
        palette=palette,
        pivots=pivots,
        parents=parents,
        add_worn_detail=add_worn_detail,
        preview_dir=preview_dir,
        seed=seed,
    )


__all__ = [
    "BODY",
    "BUMPER",
    "CATEGORY",
    "GLASS",
    "HEADLIGHT",
    "HUB",
    "HUB_DARK",
    "TAILLIGHT",
    "TRIM",
    "TYRE",
    "WheelPart",
    "add_fender_flare",
    "arched_wheel_well",
    "build_hd_wheels",
    "hd_vehicle_variants",
    "hd_wear_rules",
    "hd_wheel",
]
