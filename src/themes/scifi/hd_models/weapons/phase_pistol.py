"""2x HD version of scifi SD weapon `phase_pistol`."""

from hd_models.adapter import hd_weapon_from_sd
from themes.scifi.models.weapons import phase_pistol as _sd
from voxelkit.model import ModelSpec


def build() -> list[ModelSpec]:
    return hd_weapon_from_sd(_sd)
