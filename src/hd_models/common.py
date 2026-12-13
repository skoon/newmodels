"""Shared conventions, factories, and variant builders for HD/large-scale models."""

from collections.abc import Callable, Mapping

from voxelkit.animation import AnimationClip
from voxelkit.config import GRID_CELL_VOXELS, HD_DETAIL_FACTOR, HD_VOXEL_SIZE_M, VOXEL_SIZE_M
from voxelkit.grid import Coord, VoxelGrid, merge_grids
from voxelkit.model import Marker, ModelSpec, Part, Vec3
from voxelkit.palette import PALETTE, PaletteEntry
from voxelkit.rig import RigSpec
from voxelkit.shade import apply_shade_noise
from voxelkit.variants import WearRules, apply_wear, power_off

HD_WEAR_SEED = 2307
DEFAULT_HD_PREVIEW_DIR: Vec3 = (0.85, -1.0, 0.55)


def footprint_half_extents(
    footprint_cells: tuple[int, int],
    *,
    voxel_size: float = HD_VOXEL_SIZE_M,
) -> tuple[int, int]:
    """Return ``(half_x, half_y)`` in voxels for a footprint measured in 0.88 m world cells."""
    cell_voxels = round(GRID_CELL_VOXELS * (VOXEL_SIZE_M / voxel_size))
    return (
        footprint_cells[0] * cell_voxels // 2,
        footprint_cells[1] * cell_voxels // 2,
    )


def hd_wear_rules(
    stain_map: Mapping[str, tuple[str, ...]],
    *,
    stain_count: int = 36,
    stain_radius: tuple[int, int] = (2, 4),
    chip_chance: float = 0.03,
    dead_chance: float = 0.15,
    chip_keys: frozenset[str] | None = None,
) -> WearRules:
    """Wear rules calibrated for higher-resolution / larger voxel models."""
    return WearRules(
        stain_map=stain_map,
        stain_count=stain_count,
        chip_chance=chip_chance,
        dead_chance=dead_chance,
        chip_keys=chip_keys,
        stain_radius=stain_radius,
    )


def hd_spec(
    name: str,
    category: str,
    parts: tuple[Part, ...],
    *,
    markers: tuple[Marker, ...] = (),
    voxel_size: float = HD_VOXEL_SIZE_M,
    preview_dir: Vec3 = DEFAULT_HD_PREVIEW_DIR,
    greedy_mesh: bool = True,
    rig: RigSpec | None = None,
    animations: tuple[AnimationClip, ...] = (),
) -> ModelSpec:
    """Create an HD ModelSpec with greedy meshing enabled by default."""
    return ModelSpec(
        name=name,
        category=category,
        parts=parts,
        markers=markers,
        voxel_size=voxel_size,
        preview_dir=preview_dir,
        greedy_mesh=greedy_mesh,
        rig=rig,
        animations=animations,
    )


def _split_grid(
    worn: VoxelGrid,
    owners: dict[Coord, str],
    part_names: list[str],
) -> dict[str, VoxelGrid]:
    parts = {name: VoxelGrid() for name in part_names}
    for pos, key in worn.items():
        owner = owners.get(pos)
        if owner is not None:
            parts[owner].set(pos, key)
    return parts


def _assemble_parts(
    name: str,
    category: str,
    grids: Mapping[str, VoxelGrid],
    pivots: Mapping[str, Vec3],
    parents: Mapping[str, str | None],
    *,
    markers: tuple[Marker, ...],
    voxel_size: float,
    preview_dir: Vec3,
    greedy_mesh: bool,
    rig: RigSpec | None = None,
) -> ModelSpec:
    parts = tuple(
        Part(
            part_name,
            grid,
            pivot=pivots.get(part_name, (0.0, 0.0, 0.0)),
            parent=parents.get(part_name),
        )
        for part_name, grid in grids.items()
    )
    return hd_spec(
        name=name,
        category=category,
        parts=parts,
        markers=markers,
        voxel_size=voxel_size,
        preview_dir=preview_dir,
        greedy_mesh=greedy_mesh,
        rig=rig,
    )


def hd_variants(
    name: str,
    category: str,
    clean: VoxelGrid | Mapping[str, VoxelGrid],
    rules: WearRules,
    *,
    palette: Mapping[str, PaletteEntry] = PALETTE,
    pivots: Mapping[str, Vec3] | None = None,
    parents: Mapping[str, str | None] | None = None,
    markers: tuple[Marker, ...] = (),
    add_worn_detail: Callable[[VoxelGrid], None] | None = None,
    voxel_size: float = HD_VOXEL_SIZE_M,
    preview_dir: Vec3 = DEFAULT_HD_PREVIEW_DIR,
    greedy_mesh: bool = True,
    seed: int = HD_WEAR_SEED,
    shade_ramps: Mapping[str, tuple[str, ...]] | None = None,
    clean_shade_contrast: float = 1.0,
    power_variants: bool = True,
    rig: RigSpec | None = None,
) -> list[ModelSpec]:
    """Expand a single-part or multi-part HD model into clean/worn (x on/off) variants.

    ``shade_ramps`` mottles ramped keys after wear (worn) and before power-off.
    ``clean_shade_contrast`` (0, 1] narrows the clean variant's mottling; worn keeps full range.
    ``power_variants=False`` keeps emissives lit and returns only clean/worn.
    """

    def _shade(grid: VoxelGrid, contrast: float = 1.0) -> VoxelGrid:
        if shade_ramps is None:
            return grid
        return apply_shade_noise(grid, shade_ramps, seed, contrast=contrast)

    if isinstance(clean, VoxelGrid):
        worn = apply_wear(clean, rules, palette, seed)
        if add_worn_detail is not None:
            add_worn_detail(worn)
        powered = power_variants and any(palette[key].emission > 0 for key in clean.keys_used())
        clean = _shade(clean, clean_shade_contrast)
        worn = _shade(worn)

        def _single(variant_name: str, grid: VoxelGrid) -> ModelSpec:
            return hd_spec(
                name=variant_name,
                category=category,
                parts=(Part(variant_name, grid),),
                markers=markers,
                voxel_size=voxel_size,
                preview_dir=preview_dir,
                greedy_mesh=greedy_mesh,
            )

        if not powered:
            return [_single(f"{name}_clean", clean), _single(f"{name}_worn", worn)]
        return [
            _single(f"{name}_clean_on", clean),
            _single(f"{name}_clean_off", power_off(clean, palette)),
            _single(f"{name}_worn_on", worn),
            _single(f"{name}_worn_off", power_off(worn, palette)),
        ]

    part_pivots = pivots or {}
    part_parents = parents or {}
    owners = {pos: part_name for part_name, grid in clean.items() for pos, _ in grid.items()}
    merged = merge_grids(list(clean.values()))
    worn_merged = apply_wear(merged, rules, palette, seed)
    if add_worn_detail is not None:
        add_worn_detail(worn_merged)
    powered = power_variants and any(palette[key].emission > 0 for key in merged.keys_used())
    if shade_ramps is not None:
        clean = _split_grid(_shade(merged, clean_shade_contrast), owners, list(clean))
    worn_parts = _split_grid(_shade(worn_merged), owners, list(clean))

    def _multi(variant_name: str, part_grids: Mapping[str, VoxelGrid]) -> ModelSpec:
        return _assemble_parts(
            variant_name,
            category,
            part_grids,
            part_pivots,
            part_parents,
            markers=markers,
            voxel_size=voxel_size,
            preview_dir=preview_dir,
            greedy_mesh=greedy_mesh,
            rig=rig,
        )

    if not powered:
        return [_multi(f"{name}_clean", clean), _multi(f"{name}_worn", worn_parts)]
    return [
        _multi(f"{name}_clean_on", clean),
        _multi(
            f"{name}_clean_off",
            {part: power_off(grid, palette) for part, grid in clean.items()},
        ),
        _multi(f"{name}_worn_on", worn_parts),
        _multi(
            f"{name}_worn_off",
            {part: power_off(grid, palette) for part, grid in worn_parts.items()},
        ),
    ]


__all__ = [
    "DEFAULT_HD_PREVIEW_DIR",
    "HD_DETAIL_FACTOR",
    "HD_VOXEL_SIZE_M",
    "HD_WEAR_SEED",
    "footprint_half_extents",
    "hd_spec",
    "hd_variants",
    "hd_wear_rules",
]
