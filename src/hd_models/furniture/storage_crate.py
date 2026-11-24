"""2x HD version of Cyberpunk SD furniture `storage_crate`."""

from hd_models.adapter import hd_furniture_from_sd, hd_wear_rules_from_sd
from models.furniture import storage_crate as _sd
from voxelkit.model import ModelSpec

FOOTPRINT_CELLS = _sd.FOOTPRINT_CELLS
WEAR_RULES = hd_wear_rules_from_sd(_sd.WEAR_RULES)


def build() -> list[ModelSpec]:
    return hd_furniture_from_sd(_sd)
