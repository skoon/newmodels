"""2x HD version of superhero SD furniture `hero_command_console`."""

from hd_models.adapter import hd_furniture_from_sd, hd_wear_rules_from_sd
from themes.superhero.models.furniture import hero_command_console as _sd
from themes.superhero.palette import PALETTE
from themes.superhero.wear import DEFAULT_WEAR_RULES
from voxelkit.model import ModelSpec

FOOTPRINT_CELLS = _sd.FOOTPRINT_CELLS
WEAR_RULES = hd_wear_rules_from_sd(getattr(_sd, 'WEAR_RULES', DEFAULT_WEAR_RULES))


def build() -> list[ModelSpec]:
    return hd_furniture_from_sd(
        _sd,
        palette=PALETTE,
        default_wear_rules=DEFAULT_WEAR_RULES,
        seed=1939,
    )
