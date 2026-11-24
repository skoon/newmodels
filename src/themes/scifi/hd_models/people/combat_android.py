"""2x HD version of scifi SD person `combat_android`."""

from hd_models.adapter import hd_people_from_sd
from themes.scifi.models.people import combat_android as _sd
from voxelkit.model import ModelSpec


def build() -> list[ModelSpec]:
    return hd_people_from_sd(_sd)
