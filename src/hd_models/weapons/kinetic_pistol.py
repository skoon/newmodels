"""2x HD version of Cyberpunk SD weapon `kinetic_pistol`."""

from hd_models.adapter import hd_weapon_from_sd
from models.weapons import kinetic_pistol as _sd
from voxelkit.model import ModelSpec


def build() -> list[ModelSpec]:
    return hd_weapon_from_sd(_sd)
