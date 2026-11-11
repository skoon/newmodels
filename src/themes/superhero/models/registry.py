"""Superhero theme model registry."""

from themes.superhero.models.furniture import hero_command_console, holding_cell, trophy_case
from themes.superhero.models.people import armored_hero, caped_crusader, speedster
from themes.superhero.models.weapons import power_gauntlet, tactical_batarang
from voxelkit.model import ModelSpec

PEOPLE = (caped_crusader, speedster, armored_hero)
FURNITURE = (hero_command_console, holding_cell, trophy_case)
WEAPONS = (power_gauntlet, tactical_batarang)


def all_specs() -> list[ModelSpec]:
    return [spec for module in (*PEOPLE, *FURNITURE, *WEAPONS) for spec in module.build()]
