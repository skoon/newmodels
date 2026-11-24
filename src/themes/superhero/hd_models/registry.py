"""Registry of parallel high-detail / large-scale models for the Superhero theme."""

from themes.superhero.hd_models.furniture import hero_command_console, holding_cell, trophy_case
from themes.superhero.hd_models.people import armored_hero, caped_crusader, speedster
from themes.superhero.hd_models.weapons import power_gauntlet, tactical_batarang
from voxelkit.model import ModelSpec

STRUCTURES = ()
PROPS = ()
FURNITURE = (hero_command_console, holding_cell, trophy_case)
VEHICLES = ()
PEOPLE = (caped_crusader, speedster, armored_hero)
WEAPONS = (power_gauntlet, tactical_batarang)


def all_specs() -> list[ModelSpec]:
    return [
        spec
        for module in (*STRUCTURES, *PROPS, *FURNITURE, *VEHICLES, *PEOPLE, *WEAPONS)
        for spec in module.build()
    ]
