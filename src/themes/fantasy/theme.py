"""Fantasy theme packet definition."""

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
)
