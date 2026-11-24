"""2x HD version of fantasy SD person `wizard`."""

from hd_models.adapter import hd_people_from_sd
from themes.fantasy.models.people import wizard as _sd
from voxelkit.model import ModelSpec


def build() -> list[ModelSpec]:
    return hd_people_from_sd(_sd)
