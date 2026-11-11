"""Sci-Fi theme model registry."""

from themes.scifi.models.furniture import airlock_bulkhead, cryo_stasis_pod, holo_table
from themes.scifi.models.people import astronaut, combat_android, starship_pilot
from themes.scifi.models.weapons import phase_pistol, plasma_rifle
from voxelkit.model import ModelSpec

PEOPLE = (astronaut, combat_android, starship_pilot)
FURNITURE = (cryo_stasis_pod, holo_table, airlock_bulkhead)
WEAPONS = (plasma_rifle, phase_pistol)


def all_specs() -> list[ModelSpec]:
    return [spec for module in (*PEOPLE, *FURNITURE, *WEAPONS) for spec in module.build()]
