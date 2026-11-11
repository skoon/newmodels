"""Fantasy character builder: builds on the standard 10-part skeleton with fantasy helpers."""

from dataclasses import dataclass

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
from voxelkit.model import ModelSpec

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
    "add_pauldrons",
    "add_robe_hem",
    "add_wizard_hat",
]


def add_pauldrons(grids: dict[str, VoxelGrid], metal_key: str, trim_key: str | None = None) -> None:
    """Add armored shoulder guards on upper arms."""
    # Right arm: x spans -7..-5
    grids["upper_arm_R"].fill_box((-8, FRONT - 1, 21), (-5, BACK + 1, 23), metal_key)
    # Left arm: x spans 4..6
    grids["upper_arm_L"].fill_box((4, FRONT - 1, 21), (7, BACK + 1, 23), metal_key)
    if trim_key:
        grids["upper_arm_R"].recolor_box((-8, FRONT - 1, 23), (-5, BACK + 1, 23), trim_key)
        grids["upper_arm_L"].recolor_box((4, FRONT - 1, 23), (7, BACK + 1, 23), trim_key)


def add_robe_hem(grids: dict[str, VoxelGrid], robe_key: str) -> None:
    """Extend robe fabric down onto the upper legs so it flows smoothly."""
    for side, x0 in (("R", -4), ("L", 1)):
        grids[f"upper_leg_{side}"].recolor_box((x0, FRONT, 5), (x0 + 2, BACK, 10), robe_key)


def add_wizard_hat(head_grid: VoxelGrid, hat_key: str, band_key: str) -> None:
    """Add pointed wizard hat with wide brim on head within the 32-voxel height limit (z <= 31)."""
    # Wide brim around z=30
    head_grid.fill_box((-5, FACE - 1, 30), (4, BACK + 2, 30), hat_key)
    # Band and pointed top at z=31
    head_grid.fill_box((-3, FACE, 31), (2, BACK + 1, 31), band_key)
    head_grid.fill_box((-2, -1, 31), (1, 1, 31), hat_key)
