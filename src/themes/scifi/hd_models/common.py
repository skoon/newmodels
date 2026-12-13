"""Shared conventions, variant builders, and 2x HD character helpers for Deep Space Sci-Fi."""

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
from themes.scifi.palette import PALETTE
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec, Vec3
from voxelkit.shapes import fill_cylinder
from voxelkit.variants import WearRules


def assemble(
    name: str,
    grids: dict[str, VoxelGrid],
    *,
    preview_dir: Vec3 = DEFAULT_PERSON_PREVIEW_DIR,
) -> ModelSpec:
    """Assemble an unrigged Sci-Fi HD person until non-cyberpunk themes are wired."""
    return _hd_assemble(name, grids, preview_dir=preview_dir, rig=None)

SCIFI_HD_WEAR_SEED = 2301


def scifi_hd_variants(
    name: str,
    clean: VoxelGrid,
    rules: WearRules,
    *,
    add_worn_detail: Callable[[VoxelGrid], None] | None = None,
    preview_dir: Vec3 = DEFAULT_HD_PREVIEW_DIR,
) -> list[ModelSpec]:
    """Expand a single-part Sci-Fi HD prop into clean/worn (x on/off) variants."""
    return hd_variants(
        name,
        "props",
        clean,
        rules,
        palette=PALETTE,
        add_worn_detail=add_worn_detail,
        preview_dir=preview_dir,
        seed=SCIFI_HD_WEAR_SEED,
    )


def add_hd_eva_pack(
    torso_grid: VoxelGrid,
    pack_key: str,
    trim_key: str,
    nozzle_key: str,
    led_key: str | None = None,
) -> None:
    """Sculpt a dual-tank PLSS EVA backpack onto torso back (strictly z<=44)."""
    # Main backpack chassis (y=BACK+1..BACK+3, z=27..44)
    torso_grid.fill_box((-6, BACK + 1, 27), (5, BACK + 3, 44), pack_key)
    for x in (-6, 5):
        torso_grid.clear_box((x, BACK + 3, 27), (x, BACK + 3, 44))
    # Twin cylindrical O2 pressure bottles + radiator fins
    for cx in (-3.5, 2.5):
        fill_cylinder(torso_grid, (cx, float(BACK + 3)), 29, 41, 1.4, trim_key, axis="z")
    torso_grid.recolor_box((-5, BACK + 1, 30), (4, BACK + 3, 31), trim_key)
    # Upper shoulder RCS thruster blocks + nozzle vents
    for nx in (-5, 4):
        torso_grid.fill_box((nx, BACK + 2, 41), (nx + 1, BACK + 4, 43), nozzle_key)
    if led_key is not None:
        torso_grid.set((0, BACK + 4, 39), led_key)


def add_hd_eva_helmet(
    head_grid: VoxelGrid,
    helmet_key: str,
    visor_key: str,
    seal_key: str,
    stripe_key: str | None = None,
) -> None:
    """Sculpt a pressurized environmental helmet with panoramic reflective visor (z=48..63)."""
    # Clear protruding ear lugs & nose stub and enclose head shell
    head_grid.clear_box((-8, -1, 52), (-8, 0, 55))
    head_grid.clear_box((7, -1, 52), (7, 0, 55))
    head_grid.clear_box((-1, FACE - 1, 52), (0, FACE - 1, 54))

    head_grid.fill_box((-5, FACE + 1, 48), (4, 3, 48), seal_key)
    head_grid.fill_box((-7, FACE, 49), (6, 4, 61), helmet_key)
    for x in (-7, 6):
        for y in (FACE, 4):
            head_grid.clear_box((x, y, 49), (x, y, 61))
    head_grid.fill_box((-6, FACE + 1, 62), (5, 3, 62), helmet_key)
    head_grid.fill_box((-5, FACE + 2, 63), (4, 2, 63), helmet_key)

    # Broad curved reflective panoramic visor framed by lower seal gasket
    head_grid.recolor_box((-6, FACE, 51), (5, FACE, 51), seal_key)
    head_grid.recolor_box((-6, FACE, 52), (5, FACE, 59), visor_key)
    head_grid.fill_box((-5, FACE - 1, 52), (4, FACE - 1, 58), visor_key)
    for x in (-5, 4):
        head_grid.clear_box((x, FACE - 1, 52), (x, FACE - 1, 52))
        head_grid.clear_box((x, FACE - 1, 58), (x, FACE - 1, 58))
    # Side helmet comm housings
    for sx in (-7, 6):
        head_grid.recolor_box((sx, -1, 53), (sx, 1, 56), trim := seal_key)
        _ = trim

    if stripe_key is not None:
        head_grid.recolor_box((-1, FACE + 1, 61), (0, 3, 63), stripe_key)
        head_grid.recolor_box((-1, 4, 57), (0, 4, 61), stripe_key)


__all__ = [
    "ARM_X",
    "BACK",
    "FACE",
    "FRONT",
    "LEG_X",
    "Outfit",
    "SCIFI_HD_WEAR_SEED",
    "SKELETON",
    "add_hd_eva_helmet",
    "add_hd_eva_pack",
    "assemble",
    "build_body",
    "scifi_hd_variants",
]
