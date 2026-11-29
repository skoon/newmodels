"""Space-Age spherical fiberglass ball/egg lounge chair on tulip pedestal with burnt-orange interior."""

from themes.retro.variants import retro_variants
from themes.retro.wear import retro_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec
from voxelkit.shapes import fill_cylinder, fill_sphere

INFO = AssetInfo("office_chair_pod", "station", "props", footprint_cells=(1, 1))
RULES = retro_wear_rules(chip_keys=frozenset())


def build_clean() -> VoxelGrid:
    g = VoxelGrid()
    # Flared tulip pedestal base
    fill_cylinder(g, (-0.5, 0.5), 0, 2, 13.0, "corp_cream")
    fill_cylinder(g, (-0.5, 0.5), 3, 5, 8.0, "corp_cream")
    fill_cylinder(g, (-0.5, 0.5), 6, 10, 5.0, "corp_chrome")

    # Outer spherical cream fiberglass shell (center z=31, radius=21 -> z 10..52)
    cx, cy, cz = -0.5, 1.5, 31.0
    fill_sphere(g, (cx, cy, cz), 21.0, "corp_cream")

    # Carve open front hemisphere (-Y) and hollow interior
    for x in range(-22, 22):
        for y in range(-22, 22):
            for z in range(11, 53):
                dx, dy, dz = x - cx, y - cy, z - cz
                dist2 = dx * dx + dy * dy + dz * dz
                if dist2 <= 17.5 * 17.5 or (y < -5 and (dx * dx + dz * dz) <= 16.5 * 16.5):
                    if (x, y, z) in g:
                        g.remove((x, y, z))

    # Burnt-orange padded interior seat & curved backrest cushion
    fill_cylinder(g, (cx, cy + 1.0), 14, 19, 15.5, "corp_orange")
    for z in range(20, 41):
        r = 16.5 if z < 34 else 15.0
        for x in range(-17, 17):
            for y in range(2, 18):
                dx, dy = x - cx, y - cy
                if 12.5 * 12.5 <= dx * dx + dy * dy <= r * r:
                    g.set((x, y, z), "corp_orange")
    return g


def build() -> list[ModelSpec]:
    return retro_variants(INFO, build_clean(), power_variants=False, rules=RULES)
