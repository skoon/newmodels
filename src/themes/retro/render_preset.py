"""Retro render preset: warm grimy key light with strong emissive bloom."""

from voxelkit.theme import RenderPreset

RETRO_RENDER_PRESET = RenderPreset(
    backdrop_color=(0.022, 0.020, 0.018, 1.0),
    ambient_strength=1.15,
    key_strength=4.0,
    fill_strength=1.3,
    bloom_strength=0.6,
)
