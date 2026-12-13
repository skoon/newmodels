"""Fantasy theme packet definition."""

from themes.fantasy.hd_models import registry as fantasy_hd_registry
from themes.fantasy.models import registry as fantasy_registry
from themes.fantasy.palette import PALETTE
from themes.fantasy.render_preset import FANTASY_RENDER_PRESET
from voxelkit.theme import Theme

FANTASY_THEME = Theme(
    name="fantasy",
    display_name="High Fantasy",
    description="Swords, sorcery, taverns, and dungeons: handcrafted oak, forged iron, and mystical runes.",
    palette=PALETTE,
    render_preset=FANTASY_RENDER_PRESET,
    people=fantasy_registry.PEOPLE,
    furniture=fantasy_registry.FURNITURE,
    weapons=fantasy_registry.WEAPONS,
    spec_provider=fantasy_registry.all_specs,
    hd_structures=fantasy_hd_registry.STRUCTURES,
    hd_props=fantasy_hd_registry.PROPS,
    hd_furniture=fantasy_hd_registry.FURNITURE,
    hd_vehicles=fantasy_hd_registry.VEHICLES,
    hd_people=fantasy_hd_registry.PEOPLE,
    hd_weapons=fantasy_hd_registry.WEAPONS,
    hd_monsters=fantasy_hd_registry.MONSTERS,
    hd_spec_provider=fantasy_hd_registry.all_specs,
)
