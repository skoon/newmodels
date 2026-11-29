"""Space-Age Saturn/saucer standing floor lamp with glowing amber diffuser underneath."""

from themes.retro.palette import PALETTE
from themes.retro.variants import retro_variants
from themes.retro.wear import retro_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo, LightSpec
from voxelkit.model import Marker, ModelSpec
from voxelkit.shapes import fill_cylinder

INFO = AssetInfo(
    "office_lamp_floor",
    "station",
    "props",
    footprint_cells=(1, 1),
    lights=(LightSpec("light_lamp", PALETTE["dome_amber"].hex, 1.8, 4.0),),
)
MARKERS = (Marker("light_lamp", (0.0, 0.0, 56.0)),)
RULES = retro_wear_rules(chip_keys=frozenset())


def build_clean() -> VoxelGrid:
    g = VoxelGrid()
    # Weighted Space-Age cream dome base with orange collar
    fill_cylinder(g, (-0.5, -0.5), 0, 2, 12.0, "corp_cream")
    fill_cylinder(g, (-0.5, -0.5), 3, 5, 8.0, "corp_cream")
    fill_cylinder(g, (-0.5, -0.5), 6, 8, 4.5, "corp_orange")
    # Slender chrome stem + mid dimmer collar
    fill_cylinder(g, (-0.5, -0.5), 9, 61, 1.5, "corp_chrome")
    fill_cylinder(g, (-0.5, -0.5), 34, 36, 2.5, "corp_teal")
    # Flying-saucer canopy (mustard & cream) + glowing amber underside
    fill_cylinder(g, (-0.5, -0.5), 62, 63, 14.0, "corp_mustard")
    fill_cylinder(g, (-0.5, -0.5), 64, 66, 15.5, "corp_cream")
    fill_cylinder(g, (-0.5, -0.5), 67, 69, 11.0, "corp_mustard")
    fill_cylinder(g, (-0.5, -0.5), 70, 71, 5.0, "corp_chrome")
    fill_cylinder(g, (-0.5, -0.5), 60, 61, 9.0, "dome_amber")
    return g


def build() -> list[ModelSpec]:
    return retro_variants(INFO, build_clean(), power_variants=True, markers=MARKERS, rules=RULES)
