"""Sci-Fi theme packet definition."""

from themes.scifi.models import registry as scifi_registry
from themes.scifi.palette import PALETTE
from themes.scifi.render_preset import SCIFI_RENDER_PRESET
from voxelkit.theme import Theme

SCIFI_THEME = Theme(
    name="scifi",
    display_name="Deep Space Sci-Fi",
    description="Exploration, starships, and advanced robotics: sterile white ceramic plating, plasma containment, and deep space aesthetics.",
    palette=PALETTE,
    render_preset=SCIFI_RENDER_PRESET,
    people=scifi_registry.PEOPLE,
    furniture=scifi_registry.FURNITURE,
    weapons=scifi_registry.WEAPONS,
    spec_provider=scifi_registry.all_specs,
)
