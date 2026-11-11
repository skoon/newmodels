"""Superhero theme packet definition."""

from themes.superhero.models import registry as superhero_registry
from themes.superhero.palette import PALETTE
from themes.superhero.render_preset import SUPERHERO_RENDER_PRESET
from voxelkit.theme import Theme

SUPERHERO_THEME = Theme(
    name="superhero",
    display_name="Comic Superhero",
    description="Vibrant comic book hero aesthetic: bold spandex, high-tech exoskeletons, and tactical command headquarters.",
    palette=PALETTE,
    render_preset=SUPERHERO_RENDER_PRESET,
    people=superhero_registry.PEOPLE,
    furniture=superhero_registry.FURNITURE,
    weapons=superhero_registry.WEAPONS,
    spec_provider=superhero_registry.all_specs,
)
