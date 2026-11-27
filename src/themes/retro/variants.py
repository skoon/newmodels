"""Retro variant builder: hd_variants with the retro palette, shade ramps and wear."""

from collections.abc import Mapping
from typing import Any

from hd_models.common import hd_variants
from themes.retro.palette import PALETTE, SHADE_RAMPS
from themes.retro.wear import retro_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec

# Clean variants are the newer, lightly used look: only the two central shades of each ramp.
CLEAN_SHADE_CONTRAST = 0.4


def retro_variants(
    info: AssetInfo,
    clean: VoxelGrid | Mapping[str, VoxelGrid],
    *,
    power_variants: bool,
    **kw: Any,
) -> list[ModelSpec]:
    rules = kw.pop("rules", None) or retro_wear_rules()
    return hd_variants(
        info.id,
        info.category,
        clean,
        rules,
        palette=PALETTE,
        shade_ramps=SHADE_RAMPS,
        clean_shade_contrast=CLEAN_SHADE_CONTRAST,
        power_variants=power_variants,
        **kw,
    )
