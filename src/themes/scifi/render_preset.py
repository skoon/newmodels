"""Sci-Fi theme render preset: stark, cold deep-space lighting with vibrant plasma bloom."""

from voxelkit.theme import RenderPreset

SCIFI_RENDER_PRESET = RenderPreset(
    backdrop_color=(0.008, 0.010, 0.018, 1.0),  # deep void backdrop
    ambient_strength=1.1,
    key_strength=4.6,  # bright stark direct starlight
    fill_strength=1.2,
    bloom_strength=0.35,  # bright plasma containment bloom
    resolution_px=800,
)
