"""Registry of parallel high-detail / large-scale models for the Fantasy theme."""

from themes.fantasy.hd_models.furniture import alchemy_bench, grand_throne, tavern_table, wooden_chest
from themes.fantasy.hd_models.people import knight, rogue, wizard
from themes.fantasy.hd_models.props import alchemist_apotheca
from themes.fantasy.hd_models.structures import blacksmith_forge, wizard_portal
from themes.fantasy.hd_models.weapons import broadsword, wizard_staff
from voxelkit.model import ModelSpec

STRUCTURES = (blacksmith_forge, wizard_portal)
PROPS = (alchemist_apotheca,)
FURNITURE = (wooden_chest, tavern_table, alchemy_bench, grand_throne)
VEHICLES = ()
PEOPLE = (knight, wizard, rogue)
WEAPONS = (broadsword, wizard_staff)


def all_specs() -> list[ModelSpec]:
    return [
        spec
        for module in (*STRUCTURES, *PROPS, *FURNITURE, *VEHICLES, *PEOPLE, *WEAPONS)
        for spec in module.build()
    ]
