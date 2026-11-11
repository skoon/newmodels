"""Fantasy theme wear rules and variant generator."""

from collections.abc import Callable

from themes.fantasy.palette import PALETTE
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec, Part
from voxelkit.variants import WearRules, apply_wear, power_off

FANTASY_WEAR_SEED = 1492

DEFAULT_WEAR_RULES = WearRules(
    stain_map={
        "forged_iron": ("rust", "aged_iron"),
        "steel_blade": ("aged_iron", "blood_dried"),
        "oak_brown": ("dirt", "moss_stain"),
        "timber_light": ("dirt", "moss_stain"),
        "dungeon_stone": ("moss_stain", "stone_dark"),
        "cloth_linen": ("dirt",),
        "leather_brown": ("dirt", "leather_dark"),
    },
    stain_count=14,
    chip_chance=0.05,
    dead_chance=0.15,
    chip_keys=frozenset({"dungeon_stone", "oak_brown", "forged_iron"}),
)


def wear_rules(
    stain_map: dict[str, tuple[str, ...]],
    stain_count: int = 14,
    chip_keys: frozenset[str] | None = None,
) -> WearRules:
    return WearRules(
        stain_map=stain_map,
        stain_count=stain_count,
        chip_chance=0.05,
        dead_chance=0.15,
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
    """Clean and worn variants; pieces with emissives get extinguished/off twins."""
    worn = apply_wear(clean, rules, PALETTE, FANTASY_WEAR_SEED)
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
