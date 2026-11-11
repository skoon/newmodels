"""Hero command console: tactical curved computer station with glowing amber diagnostic displays."""

from themes.superhero.wear import DEFAULT_WEAR_RULES, furniture_variants
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

FOOTPRINT_CELLS = (1, 1)


def build() -> list[ModelSpec]:
    g = VoxelGrid()
    # Dark carbon desk base (z=0..7, x=-7..6, y=-5..5)
    g.fill_box((-7, -5, 0), (6, 5, 7), "console_housing")
    # Base floor plinth in dark armor plate
    g.recolor_box((-7, -5, 0), (6, 5, 0), "armor_dark")

    # Desk keyboard and interface surface (z=7)
    g.fill_box((-7, -5, 7), (6, 5, 7), "console_panel")
    # Tactical keyboard keys
    g.recolor_box((-4, -3, 7), (3, 2, 7), "armor_silver")

    # Raised monitor housing array against the back (z=8..20, y=3..5)
    g.fill_box((-7, 3, 8), (6, 5, 20), "console_housing")

    # Three large glowing tactical screens (amber glow)
    # Center screen
    g.fill_box((-3, 2, 10), (2, 2, 18), "console_screen_amber")
    # Left angled screen
    g.fill_box((-6, 2, 11), (-4, 2, 17), "console_screen_amber")
    # Right angled screen
    g.fill_box((3, 2, 11), (5, 2, 17), "console_screen_amber")

    return furniture_variants("hero_command_console", g, DEFAULT_WEAR_RULES)
