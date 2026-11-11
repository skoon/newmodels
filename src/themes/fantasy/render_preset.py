"""Fantasy theme render preset: warm torchlight and tavern ambience."""

from voxelkit.theme import RenderPreset

FANTASY_RENDER_PRESET = RenderPreset(
    backdrop_color=(0.022, 0.016, 0.013, 1.0),  # warm dark stone/parchment tone
    ambient_strength=1.1,
    key_strength=3.8,  # golden sunlight / firelight key
    fill_strength=1.0,
    bloom_strength=0.25,  # gentle magic glow
    resolution_px=800,
)
