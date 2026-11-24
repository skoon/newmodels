"""2x HD version of Cyberpunk SD person `corp_exec`."""

from hd_models.adapter import hd_people_from_sd
from models.people import corp_exec as _sd
from voxelkit.model import ModelSpec


def build() -> list[ModelSpec]:
    return hd_people_from_sd(_sd)
