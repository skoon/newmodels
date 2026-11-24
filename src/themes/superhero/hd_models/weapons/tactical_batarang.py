"""2x HD version of superhero SD weapon `tactical_batarang`."""

from hd_models.adapter import hd_weapon_from_sd
from themes.superhero.models.weapons import tactical_batarang as _sd
from voxelkit.model import ModelSpec


def build() -> list[ModelSpec]:
    return hd_weapon_from_sd(_sd)
