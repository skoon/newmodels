"""Higher-level sculpting primitives for large and detailed VoxelGrids.

All coordinates use integer voxel cells where voxel ``(x, y, z)`` spans
``[x, x+1] x [y, y+1] x [z, z+1]``, matching ``voxelkit.grid.VoxelGrid``.
"""

from collections import deque
from math import ceil, floor

from voxelkit.grid import NEIGHBOR_OFFSETS, Coord, VoxelGrid


def fill_cylinder(
    grid: VoxelGrid,
    center: tuple[float, float],
    start: int,
    end: int,
    radius: float,
    key: str,
    *,
    axis: str = "z",
) -> None:
    """Fill a solid cylinder extruded along ``axis`` ('x', 'y', or 'z'), inclusive."""
    if axis not in ("x", "y", "z"):
        raise ValueError(f"axis must be 'x', 'y', or 'z', got {axis!r}")
    if start > end:
        raise ValueError(f"start {start} exceeds end {end}")
    if radius < 0:
        raise ValueError(f"radius must be non-negative, got {radius}")

    ca, cb = center
    r_sq = radius * radius + 1e-9
    a0, a1 = floor(ca - radius), ceil(ca + radius)
    b0, b1 = floor(cb - radius), ceil(cb + radius)

    disc: list[tuple[int, int]] = []
    for a in range(a0, a1 + 1):
        da = a - ca
        da2 = da * da
        if da2 > r_sq:
            continue
        for b in range(b0, b1 + 1):
            db = b - cb
            if da2 + db * db <= r_sq:
                disc.append((a, b))

    for step in range(start, end + 1):
        for a, b in disc:
            if axis == "z":
                grid.set((a, b, step), key)
            elif axis == "y":
                grid.set((a, step, b), key)
            else:
                grid.set((step, a, b), key)


def fill_sphere(
    grid: VoxelGrid,
    center: tuple[float, float, float],
    radius: float,
    key: str,
) -> None:
    """Fill a solid sphere centered at ``center`` with the given voxel ``radius``."""
    if radius < 0:
        raise ValueError(f"radius must be non-negative, got {radius}")

    cx, cy, cz = center
    r_sq = radius * radius + 1e-9
    x0, x1 = floor(cx - radius), ceil(cx + radius)
    y0, y1 = floor(cy - radius), ceil(cy + radius)
    z0, z1 = floor(cz - radius), ceil(cz + radius)

    for x in range(x0, x1 + 1):
        dx2 = (x - cx) ** 2
        if dx2 > r_sq:
            continue
        for y in range(y0, y1 + 1):
            dx2_dy2 = dx2 + (y - cy) ** 2
            if dx2_dy2 > r_sq:
                continue
            for z in range(z0, z1 + 1):
                if dx2_dy2 + (z - cz) ** 2 <= r_sq:
                    grid.set((x, y, z), key)


def fill_ramp(
    grid: VoxelGrid,
    lo: Coord,
    hi: Coord,
    slope_axis: str,
    key: str,
    *,
    ascending: bool = True,
) -> None:
    """Fill a solid wedge/ramp inside inclusive box ``lo..hi`` rising along ``slope_axis``."""
    if slope_axis not in ("x", "y"):
        raise ValueError(f"slope_axis must be 'x' or 'y', got {slope_axis!r}")
    if any(a > b for a, b in zip(lo, hi)):
        raise ValueError(f"box lo {lo} exceeds hi {hi}")

    s_idx = 0 if slope_axis == "x" else 1
    span = hi[s_idx] - lo[s_idx]
    height = hi[2] - lo[2]

    for s in range(lo[s_idx], hi[s_idx] + 1):
        if span == 0:
            top_z = hi[2]
        else:
            t = (s - lo[s_idx]) / span
            if not ascending:
                t = 1.0 - t
            top_z = lo[2] + round(t * height)
        if s_idx == 0:
            grid.fill_box((s, lo[1], lo[2]), (s, hi[1], top_z), key)
        else:
            grid.fill_box((lo[0], s, lo[2]), (hi[0], s, top_z), key)


def fill_arch(
    grid: VoxelGrid,
    lo: Coord,
    hi: Coord,
    span_axis: str,
    key: str,
    *,
    thickness: int = 1,
) -> None:
    """Fill an architectural arch inside inclusive box ``lo..hi`` with a curved opening."""
    if span_axis not in ("x", "y"):
        raise ValueError(f"span_axis must be 'x' or 'y', got {span_axis!r}")
    if any(a > b for a, b in zip(lo, hi)):
        raise ValueError(f"box lo {lo} exceeds hi {hi}")
    if thickness < 1:
        raise ValueError(f"thickness must be >= 1, got {thickness}")

    s_idx = 0 if span_axis == "x" else 1
    width = hi[s_idx] - lo[s_idx] + 1
    height = hi[2] - lo[2] + 1
    rx = width / 2.0 - thickness
    open_h = height - thickness

    if rx <= 0 or open_h <= 0:
        grid.fill_box(lo, hi, key)
        return

    arch_r = min(rx, float(open_h))
    mid_s = (lo[s_idx] + hi[s_idx] + 1) / 2.0
    spring_z = (hi[2] + 1 - thickness) - arch_r

    for x in range(lo[0], hi[0] + 1):
        for y in range(lo[1], hi[1] + 1):
            sc = (x if s_idx == 0 else y) + 0.5
            ds = abs(sc - mid_s)
            for z in range(lo[2], hi[2] + 1):
                zc = z + 0.5
                in_opening = False
                if ds < rx and zc < hi[2] + 1 - thickness:
                    if zc <= spring_z:
                        in_opening = True
                    else:
                        norm = (ds / rx) ** 2 + ((zc - spring_z) / arch_r) ** 2
                        if norm < 1.0:
                            in_opening = True
                if not in_opening:
                    grid.set((x, y, z), key)


def hollow_grid(grid: VoxelGrid, *, wall_thickness: int = 1) -> VoxelGrid:
    """Return a new grid keeping only voxels within ``wall_thickness`` of empty space."""
    if wall_thickness < 1:
        raise ValueError(f"wall_thickness must be >= 1, got {wall_thickness}")

    if wall_thickness == 1:
        return VoxelGrid(
            {pos: key for pos, key in grid.items() if grid.exposed_face_count(pos) > 0}
        )

    depth: dict[Coord, int] = {}
    queue: deque[Coord] = deque()
    for pos, _ in grid.items():
        if grid.exposed_face_count(pos) > 0:
            depth[pos] = 1
            queue.append(pos)

    while queue:
        x, y, z = queue.popleft()
        d = depth[(x, y, z)]
        if d >= wall_thickness:
            continue
        for dx, dy, dz in NEIGHBOR_OFFSETS:
            nxt = (x + dx, y + dy, z + dz)
            if nxt in grid and nxt not in depth:
                depth[nxt] = d + 1
                queue.append(nxt)

    return VoxelGrid({pos: grid.get(pos) for pos in depth})


def mirror_x(grid: VoxelGrid, *, axis_x: float = 0.0) -> VoxelGrid:
    """Return a new grid containing ``grid`` plus its mirror across the plane ``x = axis_x``.

    ``axis_x`` must be an integer or half-integer. For example, ``axis_x=0.0``
    mirrors ``x=0`` (occupying ``[0, 1]``) to ``x=-1`` (occupying ``[-1, 0]``),
    matching the repo's even-width centering convention.
    """
    doubled = round(axis_x * 2)
    if abs(axis_x * 2 - doubled) > 1e-9:
        raise ValueError(f"axis_x must be an integer or half-integer, got {axis_x}")

    out = grid.copy()
    for (x, y, z), key in grid.items():
        mx = doubled - 1 - x
        out.set((mx, y, z), key)
    return out


def stamp(
    target: VoxelGrid,
    source: VoxelGrid,
    offset: Coord = (0, 0, 0),
    *,
    overwrite: bool = True,
) -> None:
    """Copy voxels from ``source`` into ``target`` shifted by ``offset``."""
    ox, oy, oz = offset
    for (x, y, z), key in source.items():
        pos = (x + ox, y + oy, z + oz)
        if overwrite or pos not in target:
            target.set(pos, key)
