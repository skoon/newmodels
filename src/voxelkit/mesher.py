"""Turn a voxel grid into quads, skipping faces hidden between adjacent voxels."""

from collections import defaultdict
from dataclasses import dataclass

from voxelkit.grid import Coord, VoxelGrid

Quad = tuple[int, int, int, int]

# Neighbor offset -> the four cell-corner offsets of that face, wound
# counter-clockwise when seen from outside so normals point outward.
FACE_CORNERS: dict[Coord, tuple[Coord, Coord, Coord, Coord]] = {
    (1, 0, 0): ((1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)),
    (-1, 0, 0): ((0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0)),
    (0, 1, 0): ((0, 1, 0), (0, 1, 1), (1, 1, 1), (1, 1, 0)),
    (0, -1, 0): ((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)),
    (0, 0, 1): ((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)),
    (0, 0, -1): ((0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 0)),
}

# For greedy meshing: (neighbor_offset, normal_axis, plane_offset, u_axis, v_axis, flip_winding)
_SLICE_SPECS: tuple[tuple[Coord, int, int, int, int, bool], ...] = (
    ((1, 0, 0), 0, 1, 1, 2, False),
    ((-1, 0, 0), 0, 0, 1, 2, True),
    ((0, 1, 0), 1, 1, 0, 2, True),
    ((0, -1, 0), 1, 0, 0, 2, False),
    ((0, 0, 1), 2, 1, 0, 1, False),
    ((0, 0, -1), 2, 0, 0, 1, True),
)


@dataclass(frozen=True)
class MeshData:
    vertices: tuple[Coord, ...]
    faces: tuple[Quad, ...]
    face_keys: tuple[str, ...]


def _make_corner(
    normal_axis: int,
    w: int,
    u_axis: int,
    u: int,
    v_axis: int,
    v: int,
) -> Coord:
    pos = [0, 0, 0]
    pos[normal_axis] = w
    pos[u_axis] = u
    pos[v_axis] = v
    return (pos[0], pos[1], pos[2])


def _build_greedy_mesh(grid: VoxelGrid) -> MeshData:
    """Merge coplanar exposed faces sharing a palette key into maximal quads."""
    vertex_index: dict[Coord, int] = {}
    faces: list[Quad] = []
    face_keys: list[str] = []

    for (dx, dy, dz), normal_axis, plane_offset, u_axis, v_axis, flip in _SLICE_SPECS:
        slices: dict[int, dict[tuple[int, int], str]] = defaultdict(dict)
        for pos, key in grid.items():
            x, y, z = pos
            if (x + dx, y + dy, z + dz) in grid:
                continue
            w = pos[normal_axis] + plane_offset
            slices[w][(pos[u_axis], pos[v_axis])] = key

        for w in sorted(slices):
            cells = slices[w]
            remaining = dict(cells)
            for u0, v0 in sorted(cells):
                key = remaining.get((u0, v0))
                if key is None:
                    continue

                u1 = u0 + 1
                while remaining.get((u1, v0)) == key:
                    u1 += 1

                v1 = v0 + 1
                while all(remaining.get((u, v1)) == key for u in range(u0, u1)):
                    v1 += 1

                for u in range(u0, u1):
                    for v in range(v0, v1):
                        del remaining[(u, v)]

                uv_corners = (
                    ((u0, v0), (u0, v1), (u1, v1), (u1, v0))
                    if flip
                    else ((u0, v0), (u1, v0), (u1, v1), (u0, v1))
                )
                quad = tuple(
                    vertex_index.setdefault(
                        _make_corner(normal_axis, w, u_axis, u, v_axis, v),
                        len(vertex_index),
                    )
                    for u, v in uv_corners
                )
                faces.append(quad)
                face_keys.append(key)

    return MeshData(tuple(vertex_index), tuple(faces), tuple(face_keys))


def build_mesh(grid: VoxelGrid, *, greedy: bool = False) -> MeshData:
    """Vertices are integer cell corners; face_keys holds one palette key per face.

    Pass ``greedy=True`` to merge adjacent coplanar faces of the same palette key
    into larger rectangles, drastically reducing triangle counts on large models.
    """
    if greedy:
        return _build_greedy_mesh(grid)

    vertex_index: dict[Coord, int] = {}
    faces: list[Quad] = []
    face_keys: list[str] = []

    for (x, y, z), key in sorted(grid.items()):
        for (dx, dy, dz), corners in FACE_CORNERS.items():
            if (x + dx, y + dy, z + dz) in grid:
                continue
            quad = tuple(
                vertex_index.setdefault((x + cx, y + cy, z + cz), len(vertex_index))
                for cx, cy, cz in corners
            )
            faces.append(quad)
            face_keys.append(key)

    return MeshData(tuple(vertex_index), tuple(faces), tuple(face_keys))
