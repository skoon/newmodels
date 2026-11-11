"""Shared weapon conventions.

The barrel runs along Y with the muzzle at y=0 pointing -Y. Each weapon has a
held version at character scale and a detail version whose voxels are
WEAPON_DETAIL_FACTOR times smaller, so both have the same real-world size.
Pivots are the grip point so a weapon can be attached straight to a hand.
"""

from voxelkit.config import VOXEL_SIZE_M, WEAPON_DETAIL_FACTOR
from voxelkit.grid import VoxelGrid
from voxelkit.model import Marker, ModelSpec, Part, Vec3

SIDE_VIEW = (1.0, -0.45, 0.3)
Span = tuple[int, int]


def box(g: VoxelGrid, length: Span, height: Span, width: Span, key: str) -> None:
    g.fill_box((width[0], length[0], height[0]), (width[1], length[1], height[1]), key)


def paint(g: VoxelGrid, length: Span, height: Span, width: Span, key: str) -> None:
    g.recolor_box((width[0], length[0], height[0]), (width[1], length[1], height[1]), key)


def _spec(name: str, grid: VoxelGrid, pivot: Vec3, muzzle: Vec3, voxel_size: float) -> ModelSpec:
    return ModelSpec(
        name=name,
        category="weapons",
        parts=(Part(name, grid, pivot=pivot),),
        markers=(Marker("muzzle", muzzle),),
        voxel_size=voxel_size,
        preview_dir=SIDE_VIEW,
    )


def weapon_specs(
    name: str,
    held: tuple[VoxelGrid, Vec3, Vec3],
    detail: tuple[VoxelGrid, Vec3, Vec3],
) -> list[ModelSpec]:
    """Each tuple is (grid, grip pivot, muzzle position) in that grid's voxel space."""
    return [
        _spec(name, *held, VOXEL_SIZE_M),
        _spec(f"{name}_detail", *detail, VOXEL_SIZE_M / WEAPON_DETAIL_FACTOR),
    ]
