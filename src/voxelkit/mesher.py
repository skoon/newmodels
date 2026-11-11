"""Turn a voxel grid into quads, skipping faces hidden between adjacent voxels."""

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


@dataclass(frozen=True)
class MeshData:
    vertices: tuple[Coord, ...]
    faces: tuple[Quad, ...]
    face_keys: tuple[str, ...]


def build_mesh(grid: VoxelGrid) -> MeshData:
    """Vertices are integer cell corners; face_keys holds one palette key per face."""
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
