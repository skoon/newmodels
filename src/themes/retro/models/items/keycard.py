"""Keycards: one card standing on edge with a coloured LED stripe, in red, blue and yellow."""

from themes.retro.models.items._item import item_info, item_variants
from voxelkit.grid import VoxelGrid
from voxelkit.model import ModelSpec

CARDS: dict[str, str] = {
    "keycard_red": "led_red",
    "keycard_blue": "led_blue",
    "keycard_yellow": "led_amber",
}
INFOS = tuple(item_info(card_id) for card_id in CARDS)


def build_card(led_key: str) -> VoxelGrid:
    g = VoxelGrid()
    g.fill_box((-5, 0, 0), (4, 0, 6), "suit_white")
    g.fill_box((-5, 0, 4), (4, 0, 5), led_key)
    g.fill_box((-4, 0, 1), (-2, 0, 2), "steel")  # contact chip
    g.fill_box((1, 0, 1), (3, 0, 1), "hull_dark")  # printed id
    return g


def build() -> list[ModelSpec]:
    specs: list[ModelSpec] = []
    for info in INFOS:
        specs += item_variants(info, build_card(CARDS[info.id]))
    return specs
