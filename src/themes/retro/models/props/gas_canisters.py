"""Gas canisters: two tall cylinders with hazard bands, valve heads, a strap rack and a lit gauge."""

from themes.retro import details
from themes.retro.variants import retro_variants
from voxelkit.grid import VoxelGrid
from voxelkit.manifest import AssetInfo
from voxelkit.model import ModelSpec
from voxelkit.shapes import fill_cylinder

INFO = AssetInfo("gas_canisters", "station", "props", footprint_cells=(1, 1))

RADIUS = 7
HEIGHT = 56
CENTRES: tuple[tuple[int, int], ...] = ((-9, 0), (9, 2))


def _canister(grid: VoxelGrid, cx: int, cy: int) -> None:
    fill_cylinder(grid, (cx, cy), 0, 2, RADIUS + 0.5, "hull_dark")
    fill_cylinder(grid, (cx, cy), 3, HEIGHT - 5, RADIUS, "hull")
    fill_cylinder(grid, (cx, cy), HEIGHT - 4, HEIGHT - 2, RADIUS - 2, "hull")
    fill_cylinder(grid, (cx, cy), HEIGHT - 1, HEIGHT - 1, RADIUS - 4, "hull_dark")
    band = (cx - RADIUS, cy - RADIUS, 34), (cx + RADIUS, cy + RADIUS, 41)
    details.hazard_stripes(grid, *band)
    # valve: neck, handwheel and a side outlet
    fill_cylinder(grid, (cx, cy), HEIGHT, HEIGHT + 2, 1.5, "rust_dark")
    fill_cylinder(grid, (cx, cy), HEIGHT + 3, HEIGHT + 3, 3, "rust_dark")
    grid.fill_box((cx + 2, cy - 1, HEIGHT + 1), (cx + 4, cy, HEIGHT + 1), "rust_dark")


def _rack(grid: VoxelGrid) -> None:
    """A dark strap across the back of both canisters, tied to a low base plate."""
    grid.fill_box((-18, -9, 0), (18, 11, 0), "hull_dark")
    for z in (20, 46):
        grid.fill_box((-17, 8, z), (17, 10, z + 1), "hull_dark")


def build_clean() -> VoxelGrid:
    grid = VoxelGrid()
    _rack(grid)
    for cx, cy in CENTRES:
        _canister(grid, cx, cy)
    gx, gy = CENTRES[0]
    grid.fill_box((gx - 2, gy - RADIUS - 1, 46), (gx + 1, gy - RADIUS - 1, 49), "bezel")
    grid.fill_box((gx - 1, gy - RADIUS - 1, 47), (gx, gy - RADIUS - 1, 48), "led_amber")
    return grid


def build() -> list[ModelSpec]:
    return retro_variants(INFO, build_clean(), power_variants=True)
