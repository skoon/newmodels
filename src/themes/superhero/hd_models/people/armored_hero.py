"""2x HD version of superhero SD person `armored_hero`."""

from hd_models.adapter import hd_people_from_sd
from themes.superhero.models.people import armored_hero as _sd
from voxelkit.model import ModelSpec


def build() -> list[ModelSpec]:
    return hd_people_from_sd(_sd)
