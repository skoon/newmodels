"""Deployable turret, folded: three hazard-yellow tripod legs clasped round a hull body, barrel up."""

from themes.retro.models.items._item import item_info, item_variants
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec
from voxelkit.shapes import fill_cylinder

INFO = item_info("deploy_turret")
# folded legs lean in from a wide foot to the body: (foot x, foot y)
LEG_FEET: tuple[tuple[int, int], ...] = ((-9, -7), (8, -7), (0, 8))


def _leg(g: VoxelGrid, fx: int, fy: int) -> None:
    for z in range(0, 14):
        t = z / 13
        x = round(fx * (1 - t * 0.6))
        y = round(fy * (1 - t * 0.6))
        g.fill_box((x - 1, y - 1, z), (x, y, z), "hazard_yellow")
    g.fill_box((fx - 2, fy - 2, 0), (fx + 1, fy + 1, 0), "hull_dark")


def build_clean() -> VoxelGrid:
    g = VoxelGrid()
    for fx, fy in LEG_FEET:
        _leg(g, fx, fy)
    g.fill_box((-5, -5, 10), (4, 4, 18), "hull")
    g.fill_box((-5, -5, 10), (4, 4, 11), "hull_dark")
    g.fill_box((-3, -6, 14), (2, -6, 16), "bezel")
    g.fill_box((-1, -6, 15), (0, -6, 15), "led_amber")
    fill_cylinder(g, (-0.5, -0.5), 19, 23, 1.5, "steel")  # barrel folded straight up
    g.fill_box((-2, -2, 19), (1, 1, 19), "hull_dark")
    return g


def build() -> list[ModelSpec]:
    return item_variants(INFO, build_clean())
