"""Sparse voxel grid: integer cell coordinates mapped to palette keys.

Axes follow Blender: +X right, -Y front, +Z up.
"""

from collections.abc import Iterator, Mapping
from itertools import product

Coord = tuple[int, int, int]

NEIGHBOR_OFFSETS: tuple[Coord, ...] = (
    (1, 0, 0),
    (-1, 0, 0),
    (0, 1, 0),
    (0, -1, 0),
    (0, 0, 1),
    (0, 0, -1),
)


def _box_cells(lo: Coord, hi: Coord) -> Iterator[Coord]:
    if any(a > b for a, b in zip(lo, hi)):
        raise ValueError(f"box lo {lo} exceeds hi {hi}")
    return product(*(range(a, b + 1) for a, b in zip(lo, hi)))


class VoxelGrid:
    def __init__(self, voxels: Mapping[Coord, str] | None = None) -> None:
        self._voxels: dict[Coord, str] = dict(voxels or {})

    def __len__(self) -> int:
        return len(self._voxels)

    def __contains__(self, pos: Coord) -> bool:
        return pos in self._voxels

    def get(self, pos: Coord) -> str | None:
        return self._voxels.get(pos)

    def items(self) -> Iterator[tuple[Coord, str]]:
        return iter(self._voxels.items())

    def keys_used(self) -> set[str]:
        return set(self._voxels.values())

    def copy(self) -> "VoxelGrid":
        return VoxelGrid(self._voxels)

    def set(self, pos: Coord, key: str) -> None:
        self._voxels[pos] = key

    def remove(self, pos: Coord) -> None:
        del self._voxels[pos]

    def fill_box(self, lo: Coord, hi: Coord, key: str) -> None:
        """Set every cell in the inclusive box, overwriting existing voxels."""
        for pos in _box_cells(lo, hi):
            self._voxels[pos] = key

    def recolor_box(self, lo: Coord, hi: Coord, key: str) -> None:
        """Change the key of voxels that already exist inside the inclusive box."""
        for pos in _box_cells(lo, hi):
            if pos in self._voxels:
                self._voxels[pos] = key

    def clear_box(self, lo: Coord, hi: Coord) -> None:
        for pos in _box_cells(lo, hi):
            self._voxels.pop(pos, None)

    def bounds(self) -> tuple[Coord, Coord]:
        """Inclusive min and max cell coordinates."""
        if not self._voxels:
            raise ValueError("empty grid has no bounds")
        axes = list(zip(*self._voxels))
        lo = (min(axes[0]), min(axes[1]), min(axes[2]))
        hi = (max(axes[0]), max(axes[1]), max(axes[2]))
        return lo, hi

    def size(self) -> Coord:
        lo, hi = self.bounds()
        return (hi[0] - lo[0] + 1, hi[1] - lo[1] + 1, hi[2] - lo[2] + 1)

    def exposed_face_count(self, pos: Coord) -> int:
        x, y, z = pos
        return sum(
            (x + dx, y + dy, z + dz) not in self._voxels
            for dx, dy, dz in NEIGHBOR_OFFSETS
        )


def merge_grids(grids: list[VoxelGrid]) -> VoxelGrid:
    merged: dict[Coord, str] = {}
    for grid in grids:
        merged.update(grid.items())
    return VoxelGrid(merged)
