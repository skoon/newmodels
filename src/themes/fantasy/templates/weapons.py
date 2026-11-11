"""Fantasy weapon helpers and conventions."""

from models.weapons.common import SIDE_VIEW, Span, box, paint, weapon_specs
from voxelkit.config import VOXEL_SIZE_M, WEAPON_DETAIL_FACTOR
from voxelkit.grid import VoxelGrid
from voxelkit.model import Marker, ModelSpec, Part, Vec3

__all__ = [
    "SIDE_VIEW",
    "Span",
    "box",
    "paint",
    "weapon_specs",
    "VOXEL_SIZE_M",
    "WEAPON_DETAIL_FACTOR",
]
