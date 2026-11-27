"""Scrap pile: a seeded low heap of rusty and hull-grey bits, a few bolts and a loose cable end."""

import random

from themes.retro.models.items._item import item_info, item_variants
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

INFO = item_info("scrap_pile")
RADIUS = 8
HEIGHT = 6
SEED = 4417
BIT_KEYS = ("rust", "rust", "rust_dark", "hull", "hull_dark")


def build_clean() -> VoxelGrid:
    rng = random.Random(SEED)
    g = VoxelGrid()
    for x in range(-RADIUS, RADIUS):
        for y in range(-RADIUS, RADIUS):
            r = ((x + 0.5) ** 2 + (y + 0.5) ** 2) ** 0.5
            if r > RADIUS:
                continue
            top = round((HEIGHT - 1) * (1 - r / RADIUS) + rng.uniform(-0.8, 0.8))
            for z in range(0, max(0, top) + 1):
                g.set((x, y, z), "rust_dark")
    # chunky bits laid over the heap
    for _ in range(22):
        x, y = rng.randint(-6, 4), rng.randint(-6, 4)
        surface = max((z for z in range(HEIGHT + 2) if (x, y, z) in g), default=-1)
        w, d, h = rng.randint(1, 3), rng.randint(1, 3), rng.randint(1, 2)
        g.fill_box((x, y, surface), (x + w - 1, y + d - 1, surface + h - 1), rng.choice(BIT_KEYS))
    for _ in range(5):
        x, y = rng.randint(-5, 4), rng.randint(-5, 4)
        surface = max((z for z in range(HEIGHT + 3) if (x, y, z) in g), default=-1)
        g.set((x, y, surface + 1), "steel")
    for i in range(5):  # cable end trailing off one side
        g.set((RADIUS - 3 + min(i, 2), -2 + i // 2, max(0, 1 - i // 3)), "cable_red")
    return g


def build() -> list[ModelSpec]:
    return item_variants(INFO, build_clean())
