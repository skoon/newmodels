"""Shared conventions, variant builders, and 2x HD character helpers for High Fantasy."""

from collections.abc import Callable

from hd_models.common import DEFAULT_HD_PREVIEW_DIR, hd_variants
from hd_models.people.base_body import (
    ARM_X,
    BACK,
    DEFAULT_PERSON_PREVIEW_DIR,
    FACE,
    FRONT,
    LEG_X,
    SKELETON,
    Outfit,
    assemble as _hd_assemble,
    build_body,
)
from themes.fantasy.palette import PALETTE
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec, Vec3
from voxelkit.variants import WearRules


def assemble(
    name: str,
    grids: dict[str, VoxelGrid],
    *,
    preview_dir: Vec3 = DEFAULT_PERSON_PREVIEW_DIR,
) -> ModelSpec:
    """Assemble an unrigged Fantasy HD person until non-cyberpunk themes are wired."""
    return _hd_assemble(name, grids, preview_dir=preview_dir, rig=None)

FANTASY_HD_WEAR_SEED = 1492


def fantasy_hd_variants(
    name: str,
    clean: VoxelGrid,
    rules: WearRules,
    *,
    add_worn_detail: Callable[[VoxelGrid], None] | None = None,
    preview_dir: Vec3 = DEFAULT_HD_PREVIEW_DIR,
) -> list[ModelSpec]:
    """Expand a single-part Fantasy HD prop into clean/worn (x on/off) variants."""
    return hd_variants(
        name,
        "props",
        clean,
        rules,
        palette=PALETTE,
        add_worn_detail=add_worn_detail,
        preview_dir=preview_dir,
        seed=FANTASY_HD_WEAR_SEED,
    )


def add_hd_pauldrons(
    grids: dict[str, VoxelGrid],
    metal_key: str,
    trim_key: str | None = None,
) -> None:
    """Sculpt chamfered shoulder pauldrons onto upper_arm_R (x<=-9) and upper_arm_L (x>=8)."""
    specs = (
        ("upper_arm_R", ARM_X["R"] - 2, ARM_X["R"] + 5),  # -16..-9 (torso is -8..7)
        ("upper_arm_L", ARM_X["L"], ARM_X["L"] + 7),      # 8..15
    )
    for part_name, x0, x1 in specs:
        g = grids[part_name]
        # Layered shoulder plate curving from z=41..45 with bevelled outer top edge
        g.fill_box((x0, FRONT - 1, 41), (x1, BACK + 1, 45), metal_key)
        outer_x = x0 if part_name.endswith("_R") else x1
        g.clear_box((outer_x, FRONT - 1, 45), (outer_x, BACK + 1, 45))
        g.clear_box((outer_x, FRONT - 1, 41), (outer_x, FRONT - 1, 44))
        g.clear_box((outer_x, BACK + 1, 41), (outer_x, BACK + 1, 44))
        if trim_key is not None:
            g.recolor_box((x0, FRONT - 1, 41), (x1, BACK + 1, 41), trim_key)
            inner_x = x1 if part_name.endswith("_R") else x0
            g.recolor_box((inner_x, FRONT - 1, 45), (inner_x, BACK + 1, 45), trim_key)


def add_hd_robe_hem(
    grids: dict[str, VoxelGrid],
    robe_key: str,
    trim_key: str | None = None,
) -> None:
    """Extend a flowing robe skirt onto upper_leg_R/L with optional lower trim band."""
    for side, x0 in (("R", LEG_X["R"]), ("L", LEG_X["L"])):
        g = grids[f"upper_leg_{side}"]
        g.recolor_box((x0, FRONT, 10), (x0 + 5, BACK, 21), robe_key)
        if trim_key is not None:
            g.recolor_box((x0, FRONT, 11), (x0 + 5, BACK, 12), trim_key)


def add_hd_wizard_hat(
    head_grid: VoxelGrid,
    hat_key: str,
    band_key: str,
) -> None:
    """Sculpt a pointed wide-brimmed wizard hat within the 64-voxel ceiling (z<=63)."""
    # Clear upper skull dome & ears above brow so brim sits naturally around z=57..58
    head_grid.clear_box((-8, FACE - 1, 58), (7, 5, 63))

    # Wide bevelled circular/octagonal brim at z=57..58 (centered: -11 + 10 + 1 == 0)
    head_grid.fill_box((-11, FACE - 3, 57), (10, 7, 58), hat_key)
    for x in (-11, 10):
        for y in (FACE - 3, 7):
            head_grid.clear_box((x, y, 57), (x, y, 58))
        head_grid.clear_box((x, FACE - 3, 58), (x, 7, 58))
    head_grid.clear_box((-11, FACE - 3, 58), (10, FACE - 3, 58))
    head_grid.clear_box((-11, 7, 58), (10, 7, 58))

    # Decorative ribbon band + tapering 5-tier pointed spire (z=59..63)
    head_grid.fill_box((-6, FACE - 1, 59), (5, 5, 59), band_key)
    head_grid.fill_box((-5, FACE, 60), (4, 4, 60), hat_key)
    head_grid.fill_box((-4, FACE + 1, 61), (3, 3, 61), hat_key)
    head_grid.fill_box((-3, FACE + 2, 62), (2, 2, 62), hat_key)
    head_grid.fill_box((-1, -2, 63), (0, 0, 63), hat_key)


__all__ = [
    "ARM_X",
    "BACK",
    "FACE",
    "FANTASY_HD_WEAR_SEED",
    "FRONT",
    "LEG_X",
    "Outfit",
    "SKELETON",
    "add_hd_pauldrons",
    "add_hd_robe_hem",
    "add_hd_wizard_hat",
    "assemble",
    "build_body",
    "fantasy_hd_variants",
]
