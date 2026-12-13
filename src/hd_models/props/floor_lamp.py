"""HD Floor Lamp: 1 x 1 world cell (0.88 x 0.88 m, ~1.60 m tall). Powered.

Freestanding industrial street-side floor lamp featuring a heavy stepped cast
circular base with trailing floor cord & foot switch, cylindrical steel mast
with chrome adjustment collars, and a hollow flared conical metal shade
housing a bright cyan neon tube core and glowing bottom rim ring.
"""

from hd_models.common import hd_variants, hd_wear_rules
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec
from voxelkit.shapes import fill_cylinder

CATEGORY = "props"
FOOTPRINT_CELLS = (1, 1)

WEAR_RULES = hd_wear_rules(
    {
        "pipe_steel": ("rust",),
        "chrome_dark": ("rust",),
        "steel_dark": ("rust", "grime"),
    },
    stain_count=18,
    stain_radius=(2, 3),
    chip_chance=0.02,
    dead_chance=0.14,
    chip_keys=frozenset({"steel_dark"}),
)


def _add_stand(g: VoxelGrid) -> None:
    # Heavy circular stepped base centered at (-0.5, -0.5)
    fill_cylinder(g, (-0.5, -0.5), 0, 1, 8.5, "steel_dark", axis="z")
    fill_cylinder(g, (-0.5, -0.5), 2, 3, 5.8, "chrome_dark", axis="z")
    fill_cylinder(g, (-0.5, -0.5), 4, 5, 3.2, "chrome", axis="z")

    # Trailing floor power cable + inline foot switch
    g.fill_box((3, 5, 0), (8, 8, 0), "cable_black")
    g.fill_box((5, 7, 0), (7, 9, 1), "bezel")
    g.set((6, 8, 1), "cap_red")

    # Cylindrical steel pole + adjustment collars
    fill_cylinder(g, (-0.5, -0.5), 6, 48, 1.4, "pipe_steel", axis="z")
    for z in (16, 32, 46):
        fill_cylinder(g, (-0.5, -0.5), z, z + 1, 2.0, "chrome", axis="z")


def _add_ring_layer(
    g: VoxelGrid, z0: int, z1: int, outer_r: float, inner_r: float, key: str
) -> None:
    cx, cy = -0.5, -0.5
    outer_sq = outer_r * outer_r + 1e-9
    inner_sq = inner_r * inner_r + 1e-9
    r_ceil = int(outer_r) + 1
    for z in range(z0, z1 + 1):
        for x in range(-r_ceil, r_ceil + 1):
            for y in range(-r_ceil, r_ceil + 1):
                d2 = (x - cx) ** 2 + (y - cy) ** 2
                if inner_sq < d2 <= outer_sq:
                    g.set((x, y, z), key)


def _add_shade(g: VoxelGrid) -> None:
    # Central glowing cyan neon diffuser core & top spider mount on mast
    fill_cylinder(g, (-0.5, -0.5), 45, 53, 2.0, "neon_cyan", axis="z")
    fill_cylinder(g, (-0.5, -0.5), 44, 44, 1.8, "chrome", axis="z")
    fill_cylinder(g, (-0.5, -0.5), 54, 55, 2.2, "chrome", axis="z")
    # Four radial chrome spider struts anchoring outer cone to central finial
    g.fill_box((-5, -1, 55), (4, 0, 55), "chrome_dark")
    g.fill_box((-1, -5, 55), (0, 4, 55), "chrome_dark")

    # Hollow stepped conical shade + solid upper cap + glowing bottom rim
    _add_ring_layer(g, 48, 50, 9.6, 7.6, "steel_dark")
    _add_ring_layer(g, 47, 47, 9.6, 8.2, "neon_cyan")
    _add_ring_layer(g, 51, 53, 7.8, 5.6, "steel_dark")
    _add_ring_layer(g, 54, 55, 5.8, 3.6, "steel_dark")
    fill_cylinder(g, (-0.5, -0.5), 56, 57, 4.0, "steel_dark", axis="z")
    fill_cylinder(g, (-0.5, -0.5), 58, 58, 2.8, "bezel", axis="z")


def _add_worn_detail(g: VoxelGrid) -> None:
    # Rust up lower pole, taped shade dent, broken bottom shade chip, pink tag
    fill_cylinder(g, (-0.5, -0.5), 6, 22, 1.4, "rust", axis="z")
    g.recolor_box((-8, -3, 50), (-5, 2, 52), "tape_grey")
    g.clear_box((7, -4, 47), (9, -1, 49))
    for x in range(4, 10):
        for y in range(-10, -2):
            if g.get((x, y, 47)) == "neon_cyan":
                g.set((x, y, 47), "neon_cyan_off")
    for step in range(5):
        g.recolor_box((-7 + step, -7 + (step // 2), 51 + (step % 3)), (-7 + step, -7 + (step // 2), 51 + (step % 3)), "graffiti_pink")


def _clean_grid() -> VoxelGrid:
    g = VoxelGrid()
    _add_stand(g)
    _add_shade(g)
    return g


def build() -> list[ModelSpec]:
    return hd_variants(
        "floor_lamp",
        CATEGORY,
        _clean_grid(),
        WEAR_RULES,
        add_worn_detail=_add_worn_detail,
        preview_dir=(0.8, -1.0, 0.45),
    )
