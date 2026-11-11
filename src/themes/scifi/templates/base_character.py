"""Sci-Fi character helpers: EVA pressure packs and environmental visors."""

from models.people.base_body import (
    ARM_X,
    BACK,
    FACE,
    FRONT,
    LEG_X,
    SKELETON,
    Outfit,
    assemble,
    build_body,
)
from voxelkit.grid import VoxelGrid

__all__ = [
    "ARM_X",
    "BACK",
    "FACE",
    "FRONT",
    "LEG_X",
    "SKELETON",
    "Outfit",
    "assemble",
    "build_body",
    "add_eva_pack",
    "add_helmet_visor",
]


def add_eva_pack(torso_grid: VoxelGrid, pack_key: str, thruster_key: str) -> None:
    """Add an EVA life-support propulsion pack on the torso back (z=14..22)."""
    torso_grid.fill_box((-3, BACK + 1, 14), (2, BACK + 1, 22), pack_key)
    # Dual RCS thruster nozzles
    torso_grid.set((-3, BACK + 1, 21), thruster_key)
    torso_grid.set((2, BACK + 1, 21), thruster_key)


def add_helmet_visor(head_grid: VoxelGrid, helmet_key: str, visor_key: str) -> None:
    """Add a pressurized environmental helmet with gold reflective or tinted visor."""
    head_grid.recolor_box((-4, FACE, 24), (3, 2, 30), helmet_key)
    # Broad spherical curved visor
    head_grid.recolor_box((-3, FACE, 26), (2, FACE, 29), visor_key)
