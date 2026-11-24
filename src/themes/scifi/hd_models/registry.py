"""Registry of parallel high-detail / large-scale models for the Sci-Fi theme."""

from themes.scifi.hd_models.furniture import airlock_bulkhead, cryo_stasis_pod, holo_table
from themes.scifi.hd_models.people import astronaut, combat_android, starship_pilot
from themes.scifi.hd_models.weapons import phase_pistol, plasma_rifle
from voxelkit.model import ModelSpec

STRUCTURES = ()
PROPS = ()
FURNITURE = (cryo_stasis_pod, holo_table, airlock_bulkhead)
VEHICLES = ()
PEOPLE = (astronaut, combat_android, starship_pilot)
WEAPONS = (plasma_rifle, phase_pistol)


def all_specs() -> list[ModelSpec]:
    return [
        spec
        for module in (*STRUCTURES, *PROPS, *FURNITURE, *VEHICLES, *PEOPLE, *WEAPONS)
        for spec in module.build()
    ]
