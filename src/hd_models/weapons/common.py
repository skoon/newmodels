"""Shared HD weapon conventions and factory helpers."""

from hd_models.common import hd_spec
from voxelkit.config import HD_VOXEL_SIZE_M, VOXEL_SIZE_M, WEAPON_DETAIL_FACTOR
from voxelkit.grid import VoxelGrid
from voxelkit.model import Marker, ModelSpec, Part, Vec3

CATEGORY = "weapons"
SIDE_VIEW: Vec3 = (1.0, -0.45, 0.3)
Span = tuple[int, int]


def box(g: VoxelGrid, length: Span, height: Span, width: Span, key: str) -> None:
    """Fill a weapon box using (length=Y, height=Z, width=X) inclusive spans."""
    g.fill_box((width[0], length[0], height[0]), (width[1], length[1], height[1]), key)


def paint(g: VoxelGrid, length: Span, height: Span, width: Span, key: str) -> None:
    """Recolor a weapon box using (length=Y, height=Z, width=X) inclusive spans."""
    g.recolor_box((width[0], length[0], height[0]), (width[1], length[1], height[1]), key)


def hd_weapon_specs(
    name: str,
    *,
    held: tuple[VoxelGrid, Vec3, Vec3],
    detail: tuple[VoxelGrid, Vec3, Vec3],
) -> list[ModelSpec]:
    """Build greedy-meshed 2x HD held and 6x detail ModelSpecs of matching real length."""
    held_grid, held_pivot, held_muzzle = held
    detail_grid, detail_pivot, detail_muzzle = detail
    return [
        hd_spec(
            name,
            CATEGORY,
            (Part(name, held_grid, pivot=held_pivot),),
            markers=(Marker("muzzle", held_muzzle),),
            voxel_size=HD_VOXEL_SIZE_M,
            preview_dir=SIDE_VIEW,
            greedy_mesh=True,
        ),
        hd_spec(
            f"{name}_detail",
            CATEGORY,
            (Part(f"{name}_detail", detail_grid, pivot=detail_pivot),),
            markers=(Marker("muzzle", detail_muzzle),),
            voxel_size=VOXEL_SIZE_M / WEAPON_DETAIL_FACTOR,
            preview_dir=SIDE_VIEW,
            greedy_mesh=True,
        ),
    ]
