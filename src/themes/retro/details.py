"""Surface detail stamps for retro models. Each mutates the grid in place."""

import random

from voxelkit.grid import Coord, VoxelGrid

_AXIS = {"x": 0, "y": 1, "z": 2}


def _face(facing: str) -> tuple[int, int, int, int]:
    """Return ``(normal_axis, sign, u_axis, v_axis)`` for a facing such as ``"-y"``."""
    if len(facing) != 2 or facing[0] not in "+-" or facing[1] not in _AXIS:
        raise ValueError(f"facing must look like '-y' or '+x', got {facing!r}")
    normal = _AXIS[facing[1]]
    sign = 1 if facing[0] == "+" else -1
    u_axis, v_axis = [a for a in range(3) if a != normal]
    return normal, sign, u_axis, v_axis


def _coord(normal: int, w: int, u_axis: int, u: int, v_axis: int, v: int) -> Coord:
    pos = [0, 0, 0]
    pos[normal] = w
    pos[u_axis] = u
    pos[v_axis] = v
    return (pos[0], pos[1], pos[2])


def _front_layer(lo: Coord, hi: Coord, normal: int, sign: int) -> int:
    return hi[normal] if sign > 0 else lo[normal]


def hazard_stripes(grid: VoxelGrid, lo: Coord, hi: Coord, *, period: int = 8) -> None:
    """Recolour existing voxels in the box with 45-degree yellow/black bands."""
    if period < 2 or period % 2:
        raise ValueError(f"hazard period must be an even number >= 2, got {period}")
    half = period // 2
    for x in range(lo[0], hi[0] + 1):
        for y in range(lo[1], hi[1] + 1):
            for z in range(lo[2], hi[2] + 1):
                if (x, y, z) in grid:
                    band = ((x + y + z) // half) % 2
                    grid.set((x, y, z), "hazard_yellow" if band == 0 else "hazard_black")


def panel_seams(
    grid: VoxelGrid,
    lo: Coord,
    hi: Coord,
    *,
    spacing: int,
    axis_face: str,
    key: str = "hull_dark",
) -> None:
    """Cut 1-voxel recessed seam lines into the box's ``axis_face`` every ``spacing`` voxels."""
    if spacing < 2:
        raise ValueError(f"seam spacing must be >= 2, got {spacing}")
    normal, sign, u_axis, v_axis = _face(axis_face)
    w = _front_layer(lo, hi, normal, sign)
    behind = w - sign
    for u in range(lo[u_axis] + 1, hi[u_axis]):
        for v in range(lo[v_axis] + 1, hi[v_axis]):
            on_u = (u - lo[u_axis]) % spacing == 0
            on_v = (v - lo[v_axis]) % spacing == 0
            if not (on_u or on_v):
                continue
            front = _coord(normal, w, u_axis, u, v_axis, v)
            if front in grid:
                grid.remove(front)
                grid.set(_coord(normal, behind, u_axis, u, v_axis, v), key)


def rivet_row(
    grid: VoxelGrid,
    start: Coord,
    end: Coord,
    *,
    every: int,
    key: str = "rust_dark",
) -> None:
    """Set a voxel every ``every`` steps along an axis-aligned line, ends included."""
    deltas = [e - s for s, e in zip(start, end)]
    moving = [i for i, d in enumerate(deltas) if d != 0]
    if len(moving) > 1:
        raise ValueError(f"rivet_row must be axis-aligned, got {start} -> {end}")
    if every < 1:
        raise ValueError(f"rivet spacing must be >= 1, got {every}")
    if not moving:
        grid.set(start, key)
        return
    axis = moving[0]
    step = 1 if deltas[axis] > 0 else -1
    for offset in range(0, abs(deltas[axis]) + 1, every):
        pos = list(start)
        pos[axis] += offset * step
        grid.set((pos[0], pos[1], pos[2]), key)


def crt_screen(grid: VoxelGrid, lo: Coord, hi: Coord, *, facing: str = "-y", seed: int) -> None:
    """Fill the box as a CRT: bezel rim, dim green field, seeded bright text rows on the front."""
    normal, sign, u_axis, v_axis = _face(facing)
    rng = random.Random(seed)
    w_front = _front_layer(lo, hi, normal, sign)
    for w in range(lo[normal], hi[normal] + 1):
        for u in range(lo[u_axis], hi[u_axis] + 1):
            for v in range(lo[v_axis], hi[v_axis] + 1):
                rim = u in (lo[u_axis], hi[u_axis]) or v in (lo[v_axis], hi[v_axis])
                key = "bezel" if rim or w != w_front else "crt_green_dim"
                grid.set(_coord(normal, w, u_axis, u, v_axis, v), key)
    u_lo, u_hi = lo[u_axis] + 2, hi[u_axis] - 2
    for v in range(hi[v_axis] - 2, lo[v_axis] + 1, -2):
        u = u_lo
        while u <= u_hi:
            run = rng.randint(1, 4)
            if rng.random() < 0.7:
                for du in range(run):
                    if u + du <= u_hi:
                        grid.set(_coord(normal, w_front, u_axis, u + du, v_axis, v), "crt_green")
            u += run + 1


def led_grid(
    grid: VoxelGrid,
    lo: Coord,
    hi: Coord,
    *,
    facing: str,
    seed: int,
    keys: tuple[str, ...],
) -> None:
    """Scatter seeded LEDs from ``keys`` on every other front-face voxel of the box."""
    if not keys:
        raise ValueError("led_grid needs at least one LED key")
    normal, sign, u_axis, v_axis = _face(facing)
    rng = random.Random(seed)
    w = _front_layer(lo, hi, normal, sign)
    for u in range(lo[u_axis], hi[u_axis] + 1, 2):
        for v in range(lo[v_axis], hi[v_axis] + 1, 2):
            if rng.random() < 0.55:
                grid.set(_coord(normal, w, u_axis, u, v_axis, v), rng.choice(keys))
