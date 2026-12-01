"""Derelict-act helpers: re-colour station geometry into its ruined palette, with heavier wear."""

from collections.abc import Mapping
from typing import Any

from themes.retro.variants import retro_variants
from themes.retro.wear import DEFAULT_STAIN_MAP, retro_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec
from voxelkit.variants import WearRules

DERELICT_RECOLOUR: Mapping[str, str] = {
    "hull": "dhull",
    "deck": "ddeck",
    "grate": "rust_dark",
    "hazard_yellow": "hazard_faded",
}

DERELICT_STAIN_MAP: Mapping[str, tuple[str, ...]] = {
    **DEFAULT_STAIN_MAP,
    "dhull": ("rust", "rust_dark", "hull_dark"),
    "ddeck": ("rust_dark", "hull_dark"),
    "grate": ("rust", "rust_dark"),
    "crate_wood": ("rust_dark", "hull_dark"),
    "growth": ("rust_dark", "alien_dark"),
}


def recolour(grid: VoxelGrid, mapping: Mapping[str, str]) -> VoxelGrid:
    """A new grid with every voxel in place; keys named in ``mapping`` are swapped, others kept."""
    return VoxelGrid({pos: mapping.get(key, key) for pos, key in grid.items()})


def derelict_wear_rules() -> WearRules:
    return retro_wear_rules(
        stain_map=DERELICT_STAIN_MAP,
        stain_count=56,
        chip_chance=0.035,
        dead_chance=0.3,
        chip_keys=frozenset({"hull", "hull_dark", "dhull", "ddeck", "rust", "crate_wood"}),
    )


def derelict_variants(
    info: AssetInfo,
    clean: VoxelGrid | Mapping[str, VoxelGrid],
    *,
    power_variants: bool,
    **kw: Any,
) -> list[ModelSpec]:
    rules = kw.pop("rules", None) or derelict_wear_rules()
    return retro_variants(info, clean, power_variants=power_variants, rules=rules, **kw)
