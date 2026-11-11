"""Fantasy theme model registry."""

from themes.fantasy.models.furniture import alchemy_bench, grand_throne, tavern_table, wooden_chest
from themes.fantasy.models.people import knight, rogue, wizard
from themes.fantasy.models.weapons import broadsword, wizard_staff
from voxelkit.model import ModelSpec

PEOPLE = (knight, wizard, rogue)
FURNITURE = (wooden_chest, tavern_table, alchemy_bench, grand_throne)
WEAPONS = (broadsword, wizard_staff)


def all_specs() -> list[ModelSpec]:
    return [spec for module in (*PEOPLE, *FURNITURE, *WEAPONS) for spec in module.build()]
