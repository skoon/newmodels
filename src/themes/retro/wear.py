"""Retro wear rules: light rust spotting and grime on paint, burnt-out lights.

Kept light on purpose: worn variants mark used areas, not ancient wrecks.
"""

from collections.abc import Mapping

from hd_models.common import hd_wear_rules
from voxelkit.variants import WearRules

DEFAULT_STAIN_MAP: Mapping[str, tuple[str, ...]] = {
    "hull": ("rust", "rust_dark", "hull_dark"),
    "hull_dark": ("rust_dark",),
    "rust": ("rust_dark",),
    "grate": ("rust", "rust_dark"),
    "crate_wood": ("rust_dark",),
    "hazard_yellow": ("rust", "hazard_black"),
    "suit_orange": ("hull_dark", "rust_dark"),
    "suit_yellow": ("hull_dark", "rust"),
    "suit_white": ("hull", "hull_dark"),
    "steel": ("rust", "steel_dark"),
    "corp_cream": ("hull", "hull_dark"),
    "corp_teal": ("hull_dark", "steel_dark"),
    "corp_orange": ("rust_dark", "hull_dark"),
    "corp_mustard": ("rust_dark", "hull_dark"),
    "corp_avocado": ("hull_dark", "rust_dark"),
    "corp_walnut": ("rust_dark", "hull_dark"),
    "corp_chrome": ("steel_dark", "rust_dark"),
    "foliage_green": ("rust_dark",),
}


def retro_wear_rules(
    *,
    stain_map: Mapping[str, tuple[str, ...]] = DEFAULT_STAIN_MAP,
    stain_count: int = 14,
    chip_chance: float = 0.015,
    dead_chance: float = 0.15,
    chip_keys: frozenset[str] | None = frozenset({"hull", "hull_dark", "rust", "crate_wood"}),
) -> WearRules:
    return hd_wear_rules(
        stain_map,
        stain_count=stain_count,
        chip_chance=chip_chance,
        dead_chance=dead_chance,
        chip_keys=chip_keys,
    )
