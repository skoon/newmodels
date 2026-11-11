"""Sci-Fi theme wear rules and variant generator."""

from collections.abc import Callable

from themes.scifi.palette import PALETTE
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec, Part
from voxelkit.variants import WearRules, apply_wear, power_off

SCIFI_WEAR_SEED = 2301

DEFAULT_WEAR_RULES = WearRules(
    stain_map={
        "hull_white": ("burn_mark", "scuff_black", "heat_tint"),
        "hull_grey": ("scuff_black", "burn_mark"),
        "hull_dark": ("scuff_black", "heat_tint"),
        "carbon_black": ("scuff_black",),
        "hazard_orange": ("scuff_black", "burn_mark"),
        "hazard_yellow": ("scuff_black", "burn_mark"),
        "interior_floor": ("scuff_black", "hull_grey"),
    },
    stain_count=12,
    chip_chance=0.04,
    dead_chance=0.12,
    chip_keys=frozenset({"hull_white", "hull_grey", "hull_dark", "interior_floor"}),
)


def wear_rules(
    stain_map: dict[str, tuple[str, ...]],
    stain_count: int = 12,
    chip_keys: frozenset[str] | None = None,
) -> WearRules:
    return WearRules(
        stain_map=stain_map,
        stain_count=stain_count,
        chip_chance=0.04,
        dead_chance=0.12,
        chip_keys=chip_keys,
    )


def _spec(name: str, grid: VoxelGrid) -> ModelSpec:
    return ModelSpec(name=name, category="furniture", parts=(Part(name, grid),))


def _is_powered(grid: VoxelGrid) -> bool:
    return any(PALETTE[key].emission > 0 for key in grid.keys_used())


def furniture_variants(
    name: str,
    clean: VoxelGrid,
    rules: WearRules,
    add_worn_detail: Callable[[VoxelGrid], None] | None = None,
) -> list[ModelSpec]:
    """Clean and worn variants; pieces with emissives get powered-off twins."""
    worn = apply_wear(clean, rules, PALETTE, SCIFI_WEAR_SEED)
    if add_worn_detail is not None:
        add_worn_detail(worn)

    if not _is_powered(clean):
        return [_spec(f"{name}_clean", clean), _spec(f"{name}_worn", worn)]
    return [
        _spec(f"{name}_clean_on", clean),
        _spec(f"{name}_clean_off", power_off(clean, PALETTE)),
        _spec(f"{name}_worn_on", worn),
        _spec(f"{name}_worn_off", power_off(worn, PALETTE)),
    ]
