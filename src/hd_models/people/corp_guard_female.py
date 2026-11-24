"""2x HD version of Cyberpunk SD person `corp_guard_female`."""

from hd_models.adapter import hd_people_from_sd
from models.people import corp_guard_female as _sd
from voxelkit.model import ModelSpec


def build() -> list[ModelSpec]:
    return hd_people_from_sd(_sd)
