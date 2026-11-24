"""2x HD version of scifi SD person `starship_pilot`."""

from hd_models.adapter import hd_people_from_sd
from themes.scifi.models.people import starship_pilot as _sd
from voxelkit.model import ModelSpec


def build() -> list[ModelSpec]:
    return hd_people_from_sd(_sd)
