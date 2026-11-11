"""Superhero character helpers: cape draping, chest emblems, and cowls."""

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
    "add_cape",
    "add_cowl_ears",
]


def add_cape(torso_grid: VoxelGrid, cape_key: str) -> None:
    """Add a flowing cape against the back of the torso (z=11..23, y=BACK+1)."""
    # Cape collar wrap
    torso_grid.fill_box((-3, BACK, 22), (2, BACK + 1, 23), cape_key)
    # Flowing cape sheet down the back
    torso_grid.fill_box((-4, BACK + 1, 11), (3, BACK + 1, 22), cape_key)


def add_cowl_ears(head_grid: VoxelGrid, cowl_key: str) -> None:
    """Add pointed bat-like ear fins on the cowl top (staying strictly at z <= 31)."""
    head_grid.set((-3, 0, 31), cowl_key)
    head_grid.set((2, 0, 31), cowl_key)
