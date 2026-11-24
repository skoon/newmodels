"""2x HD version of superhero SD person `speedster`."""

from hd_models.adapter import hd_people_from_sd
from themes.superhero.models.people import speedster as _sd
from voxelkit.model import ModelSpec


def build() -> list[ModelSpec]:
    return hd_people_from_sd(_sd)
