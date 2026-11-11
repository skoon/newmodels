"""Clean/worn and powered variants for vehicles.

A vehicle is a `body` part plus one part per wheel, each wheel pivoted at its
axle so it can spin in-engine. Wear runs over the merged vehicle and is then
split back onto the parts it came from, so a stain or a chip still lands on the
surface it belongs to.
"""

from collections.abc import Callable

from models.furniture.wear import WEAR_SEED, wear_rules
from voxelkit.grid import VoxelGrid, merge_grids
from voxelkit.model import ModelSpec, Part, Vec3
from voxelkit.palette import PALETTE
from voxelkit.variants import WearRules, apply_wear, power_off

CATEGORY = "vehicles"
BODY = "body"


def assemble(name: str, grids: dict[str, VoxelGrid], pivots: dict[str, Vec3]) -> ModelSpec:
    parts = tuple(
        Part(
            part_name,
            grid,
            pivot=pivots[part_name],
            parent=None if part_name == BODY else BODY,
        )
        for part_name, grid in grids.items()
    )
    return ModelSpec(name=name, category=CATEGORY, parts=parts)


def _split(worn: VoxelGrid, owners: dict[tuple[int, int, int], str],
           names: list[str]) -> dict[str, VoxelGrid]:
    parts = {name: VoxelGrid() for name in names}
    for pos, key in worn.items():
        owner = owners.get(pos)
        if owner is not None:
            parts[owner].set(pos, key)
    return parts


def vehicle_variants(
    name: str,
    grids: dict[str, VoxelGrid],
    pivots: dict[str, Vec3],
    rules: WearRules,
    add_worn_detail: Callable[[VoxelGrid], None] | None = None,
) -> list[ModelSpec]:
    owners = {pos: part for part, grid in grids.items() for pos, _ in grid.items()}
    merged = merge_grids(list(grids.values()))
    worn_merged = apply_wear(merged, rules, PALETTE, WEAR_SEED)
    if add_worn_detail is not None:
        add_worn_detail(worn_merged)
    worn = _split(worn_merged, owners, list(grids))

    powered = any(PALETTE[key].emission > 0 for key in merged.keys_used())
    if not powered:
        return [
            assemble(f"{name}_clean", grids, pivots),
            assemble(f"{name}_worn", worn, pivots),
        ]
    return [
        assemble(f"{name}_clean_on", grids, pivots),
        assemble(f"{name}_clean_off",
                 {part: power_off(grid, PALETTE) for part, grid in grids.items()}, pivots),
        assemble(f"{name}_worn_on", worn, pivots),
        assemble(f"{name}_worn_off",
                 {part: power_off(grid, PALETTE) for part, grid in worn.items()}, pivots),
    ]


__all__ = ["BODY", "CATEGORY", "WEAR_SEED", "assemble", "vehicle_variants", "wear_rules"]
