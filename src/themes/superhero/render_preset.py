"""Superhero theme render preset: dramatic high-contrast comic rim lighting."""

from voxelkit.theme import RenderPreset

SUPERHERO_RENDER_PRESET = RenderPreset(
    backdrop_color=(0.014, 0.015, 0.022, 1.0),  # dark slate comic studio backdrop
    ambient_strength=1.2,
    key_strength=4.2,  # bold crisp key light
    fill_strength=1.4,
    bloom_strength=0.30,  # crisp heroic glow on reactors and emblems
    resolution_px=800,
)
