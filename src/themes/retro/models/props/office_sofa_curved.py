"""Space-Age curved ribbed avocado lounge sofa on twin circular chrome ring pedestals."""

from themes.retro.variants import retro_variants
from themes.retro.wear import retro_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec
from voxelkit.shapes import fill_cylinder

INFO = AssetInfo("office_sofa_curved", "station", "props", footprint_cells=(2, 1))
RULES = retro_wear_rules(chip_keys=frozenset())


def build_clean() -> VoxelGrid:
    g = VoxelGrid()
    # Twin circular chrome pedestals
    for cx in (-30.5, 29.5):
        fill_cylinder(g, (cx, 0.5), 0, 1, 13.0, "corp_chrome")
        fill_cylinder(g, (cx, 0.5), 2, 5, 5.0, "corp_chrome")

    # Organic curved seat cushion: sweeps slightly forward on the left (-X) like ref 2cayg7687wkb1
    for x in range(-52, 52):
        # Smooth organic curve: deeper forward on left (-40..-10)
        t = (x + 52) / 103.0
        y_front = round(-20 + 6 * (1.0 - (1.0 - t) ** 2) - 4 * (1.0 if x < -8 else 0.0) * (1.0 - abs(x + 28) / 26.0))
        y_front = max(-24, min(-12, y_front))
        y_back = 18 - (abs(x) // 18)
        # Tapered ends
        edge_drop = max(0, (abs(x) - 42) // 3)
        z_lo = 6 + edge_drop
        z_hi = 17 - edge_drop // 2
        g.fill_box((x, y_front, z_lo), (x, y_back, z_hi), "corp_avocado")
        # Horizontal rib groove on front nose
        g.recolor_box((x, y_front, 11), (x, y_front, 11), "corp_teal")

    # Sweeping reclined backrest with horizontal rib channels
    for x in range(-50, 50):
        edge_drop = max(0, (abs(x) - 38) // 2)
        top_z = 36 - edge_drop
        if top_z < 20:
            continue
        for z in range(18, top_z + 1):
            y_back = 15 + (z - 18) // 3
            y_front = y_back - 7
            # Horizontal rib every 4 voxels on the front face of the backrest
            is_rib = (z % 4 == 0)
            g.fill_box((x, y_front, z), (x, y_back, z), "corp_avocado")
            if is_rib:
                g.set((x, y_front, z), "corp_teal")
    return g


def build() -> list[ModelSpec]:
    return retro_variants(INFO, build_clean(), power_variants=False, rules=RULES)
