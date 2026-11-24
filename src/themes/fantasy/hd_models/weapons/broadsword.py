"""2x HD version of fantasy SD weapon `broadsword`."""

from hd_models.adapter import hd_weapon_from_sd
from themes.fantasy.models.weapons import broadsword as _sd
from voxelkit.model import ModelSpec


def build() -> list[ModelSpec]:
    return hd_weapon_from_sd(_sd)
