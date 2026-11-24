"""2x HD version of Cyberpunk SD vehicle `motorcycle`."""

from hd_models.adapter import hd_vehicle_from_sd, hd_wear_rules_from_sd
from models.vehicles import motorcycle as _sd
from voxelkit.model import ModelSpec

FOOTPRINT_CELLS = _sd.FOOTPRINT_CELLS
WHEEL_COUNT = _sd.WHEEL_COUNT
WEAR_RULES = hd_wear_rules_from_sd(_sd.WEAR_RULES)


def build() -> list[ModelSpec]:
    return hd_vehicle_from_sd(_sd)
