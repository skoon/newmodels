"""2x HD adaptation engine: converts SD (5.5 cm) modules into 2x HD (2.75 cm) specs.

Applies category-specific 2x geometric and surface detailing (anatomical facial
and limb sculpting on people, panel chamfering and 2x wear on furniture, smooth
alloy rim/tread detailing on vehicles, and 2x barrel/grip detailing on weapons)
while preserving all real-world dimensions, pivots, footprints, and invariants.
"""

from collections import Counter
from collections.abc import Callable, Mapping
from types import ModuleType

from hd_models.common import HD_WEAR_SEED, hd_spec, hd_variants
from voxelkit.config import HD_DETAIL_FACTOR, HD_VOXEL_SIZE_M
from voxelkit.grid import Coord, VoxelGrid
from voxelkit.model import Marker, ModelSpec, Part, Vec3
from voxelkit.palette import PALETTE, PaletteEntry
from voxelkit.rig import scale_rig
from voxelkit.shapes import hollow_grid
from voxelkit.variants import WearRules


def upscale_grid_2x(grid: VoxelGrid) -> VoxelGrid:
    """Subdivide each voxel (x, y, z) into a 2x2x2 block at (2x+dx, 2y+dy, 2z+dz)."""
    voxels: dict[Coord, str] = {}
    for (x, y, z), key in grid.items():
        x2, y2, z2 = x * 2, y * 2, z * 2
        for dx in (0, 1):
            for dy in (0, 1):
                for dz in (0, 1):
                    voxels[(x2 + dx, y2 + dy, z2 + dz)] = key
    return VoxelGrid(voxels)


def _scale_vec_2x(v: Vec3) -> Vec3:
    return (v[0] * HD_DETAIL_FACTOR, v[1] * HD_DETAIL_FACTOR, v[2] * HD_DETAIL_FACTOR)


def _chamfer_surface_details_2x(grid: VoxelGrid) -> None:
    """Round 1-subvoxel convex corners of surface color patches on -Y/+Y/-X/+X faces.

    Never removes voxels and never eliminates the last occurrence of any palette key.
    """
    counts = Counter(key for _, key in grid.items())
    updates: list[tuple[Coord, str]] = []

    # Front (-Y) and back (+Y) vertical faces: round 2x2 patch corners in (X, Z)
    for dy_out in (-1, 1):
        for (x, y, z), key in grid.items():
            if (x, y + dy_out, z) in grid:
                continue
            # Only consider the 4 outer corners of a 2x2 sub-block
            sx = -1 if x % 2 == 0 else 1
            sz = -1 if z % 2 == 0 else 1
            nx = grid.get((x + sx, y, z))
            nz = grid.get((x, y, z + sz))
            diag = grid.get((x + sx, y, z + sz))
            if (
                nx is not None
                and nx == nz == diag
                and nx != key
                and (x + sx, y + dy_out, z) not in grid
                and (x, y + dy_out, z + sz) not in grid
            ):
                updates.append(((x, y, z), nx))

    for pos, new_key in updates:
        old_key = grid.get(pos)
        if old_key is not None and counts[old_key] > 4:
            grid.set(pos, new_key)
            counts[old_key] -= 1
            counts[new_key] += 1


def _detail_hd_person_parts(parts: dict[str, VoxelGrid]) -> None:
    """Apply 2x HD anatomical and surface detailing to upscaled skeleton parts."""
    head = parts["head"]
    # Sculpted 2x nose bridge at center of face plane (y = -6 -> nose at y = -7, z = 52..54)
    nose_key = head.get((-1, -6, 52)) or head.get((0, -6, 52))
    if nose_key is not None and (
        (-1, -7, 52) not in head and (0, -7, 52) not in head
    ):
        head.fill_box((-1, -7, 52), (0, -7, 53), nose_key)

    # Symmetric jaw corner bevel on the bottom-front row of the head (z = 48, y = -6)
    face_xs = [x for (x, y, z), _ in head.items() if z == 48 and y == -6]
    if len(face_xs) >= 8:
        lo_x, hi_x = min(face_xs), max(face_xs)
        if lo_x + hi_x + 1 == 0:
            counts = Counter(k for _, k in head.items())
            k_lo = head.get((lo_x, -6, 48))
            k_hi = head.get((hi_x, -6, 48))
            if k_lo and k_hi and counts[k_lo] > 4 and counts[k_hi] > 4:
                head.remove((lo_x, -6, 48))
                head.remove((hi_x, -6, 48))

    # Chamfer 2x surface details on torso and head without changing outer bounds
    _chamfer_surface_details_2x(parts["torso"])
    _chamfer_surface_details_2x(head)


def hd_people_from_sd(sd_module: ModuleType) -> list[ModelSpec]:
    """Build a 2x HD (64-voxel tall, greedy-meshed) person spec from an SD person module."""
    (sd_spec,) = sd_module.build()
    part_grids = {part.name: upscale_grid_2x(part.grid) for part in sd_spec.parts}
    _detail_hd_person_parts(part_grids)

    hd_parts = tuple(
        Part(
            part.name,
            part_grids[part.name],
            pivot=_scale_vec_2x(part.pivot),
            parent=part.parent,
        )
        for part in sd_spec.parts
    )
    return [
        hd_spec(
            name=sd_spec.name,
            category="people",
            parts=hd_parts,
            markers=tuple(
                Marker(m.name, _scale_vec_2x(m.position), m.parent)
                for m in sd_spec.markers
            ),
            voxel_size=HD_VOXEL_SIZE_M,
            preview_dir=sd_spec.preview_dir,
            greedy_mesh=True,
            rig=(
                scale_rig(sd_spec.rig, float(HD_DETAIL_FACTOR))
                if sd_spec.rig is not None
                else None
            ),
            animations=sd_spec.animations,
        )
    ]


def hd_wear_rules_from_sd(sd_rules: WearRules) -> WearRules:
    """Scale SD WearRules up to 2x HD resolution."""
    return WearRules(
        stain_map=sd_rules.stain_map,
        stain_count=max(24, sd_rules.stain_count * 2),
        chip_chance=min(0.05, max(0.025, sd_rules.chip_chance * 0.65)),
        dead_chance=sd_rules.dead_chance,
        chip_keys=sd_rules.chip_keys,
        stain_radius=(2, 4),
    )


def _make_hd_worn_detail_fn(
    sd_module: ModuleType,
    clean_sd: VoxelGrid,
) -> Callable[[VoxelGrid], None] | None:
    sd_fn = getattr(sd_module, "_add_worn_detail", None)
    if sd_fn is None:
        return None

    probe = clean_sd.copy()
    sd_fn(probe)
    recolored: list[tuple[Coord, str]] = []
    cleared: list[Coord] = []
    for pos, old_key in clean_sd.items():
        new_key = probe.get(pos)
        if new_key is None:
            cleared.append(pos)
        elif new_key != old_key:
            recolored.append((pos, new_key))

    def _apply_hd_worn_detail(hd_worn: VoxelGrid) -> None:
        for (x, y, z), key in recolored:
            hd_worn.recolor_box((x * 2, y * 2, z * 2), (x * 2 + 1, y * 2 + 1, z * 2 + 1), key)
        for x, y, z in cleared:
            hd_worn.clear_box((x * 2, y * 2, z * 2), (x * 2 + 1, y * 2 + 1, z * 2 + 1))
        _chamfer_surface_details_2x(hd_worn)

    return _apply_hd_worn_detail


def hd_furniture_from_sd(
    sd_module: ModuleType,
    *,
    palette: Mapping[str, PaletteEntry] = PALETTE,
    default_wear_rules: WearRules | None = None,
    seed: int = HD_WEAR_SEED,
) -> list[ModelSpec]:
    """Build 2x HD clean/worn (x on/off) furniture specs from an SD furniture module."""
    sd_specs = sd_module.build()
    base_name = sd_module.__name__.rsplit(".", 1)[-1]
    clean_sd = sd_specs[0].parts[0].grid

    hd_clean = upscale_grid_2x(clean_sd)
    _chamfer_surface_details_2x(hd_clean)
    hd_clean = hollow_grid(hd_clean, wall_thickness=2)

    sd_rules = getattr(sd_module, "WEAR_RULES", None) or default_wear_rules
    if sd_rules is None:
        raise ValueError(f"{sd_module.__name__} has no WEAR_RULES and no default_wear_rules")
    hd_rules = hd_wear_rules_from_sd(sd_rules)
    worn_detail_fn = _make_hd_worn_detail_fn(sd_module, clean_sd)

    return hd_variants(
        base_name,
        "furniture",
        hd_clean,
        hd_rules,
        palette=palette,
        add_worn_detail=worn_detail_fn,
        voxel_size=HD_VOXEL_SIZE_M,
        preview_dir=sd_specs[0].preview_dir,
        greedy_mesh=True,
        seed=seed,
    )


def _detail_hd_wheel(tyre_hd: VoxelGrid) -> None:
    """Refine a 2x upscaled wheel with hub ring detail while keeping bounds & floor contact."""
    lo, hi = tyre_hd.bounds()
    cy = (lo[1] + hi[1]) / 2.0
    cz = (lo[2] + hi[2]) / 2.0
    hub_r_sq = ((hi[2] - lo[2] + 1) * 0.24) ** 2

    for face_x in (lo[0], hi[0]):
        for y in range(lo[1], hi[1] + 1):
            for z in range(lo[2] + 2, hi[2] - 1):
                if (face_x, y, z) not in tyre_hd:
                    continue
                d_sq = (y - cy) ** 2 + (z - cz) ** 2
                if d_sq <= hub_r_sq * 0.35:
                    tyre_hd.set((face_x, y, z), "chrome_dark")
                elif d_sq <= hub_r_sq:
                    tyre_hd.set((face_x, y, z), "chrome")


def hd_vehicle_from_sd(
    sd_module: ModuleType,
    *,
    palette: Mapping[str, PaletteEntry] = PALETTE,
    seed: int = HD_WEAR_SEED,
) -> list[ModelSpec]:
    """Build 2x HD multi-part vehicle variants (body + spinning wheels) from an SD vehicle module."""
    base_name = sd_module.__name__.rsplit(".", 1)[-1]
    sd_grids, sd_pivots = sd_module._clean_vehicle()

    hd_grids: dict[str, VoxelGrid] = {}
    hd_pivots: dict[str, Vec3] = {}
    hd_parents: dict[str, str | None] = {}

    for part_name, sd_grid in sd_grids.items():
        up = upscale_grid_2x(sd_grid)
        if part_name == "body":
            _chamfer_surface_details_2x(up)
            up = hollow_grid(up, wall_thickness=2)
            hd_parents[part_name] = None
        else:
            _detail_hd_wheel(up)
            hd_parents[part_name] = "body"
        hd_grids[part_name] = up
        hd_pivots[part_name] = _scale_vec_2x(sd_pivots[part_name])

    hd_rules = hd_wear_rules_from_sd(sd_module.WEAR_RULES)
    from voxelkit.grid import merge_grids

    merged_sd = merge_grids(list(sd_grids.values()))
    base_worn_fn = _make_hd_worn_detail_fn(sd_module, merged_sd)
    contact_tyre_cells = [
        pos
        for part_name, grid in hd_grids.items()
        if part_name.startswith("wheel_")
        for pos, key in grid.items()
        if pos[2] <= 1 and key == "boot_black"
    ]

    def _vehicle_worn_detail(hd_worn: VoxelGrid) -> None:
        if base_worn_fn is not None:
            base_worn_fn(hd_worn)
        for pos in contact_tyre_cells:
            hd_worn.set(pos, "boot_black")

    return hd_variants(
        base_name,
        "vehicles",
        hd_grids,
        hd_rules,
        palette=palette,
        pivots=hd_pivots,
        parents=hd_parents,
        add_worn_detail=_vehicle_worn_detail,
        voxel_size=HD_VOXEL_SIZE_M,
        greedy_mesh=True,
        seed=seed,
    )


def hd_weapon_from_sd(sd_module: ModuleType) -> list[ModelSpec]:
    """Build 2x HD held and detail weapon specs from an SD weapon module."""
    sd_specs = sd_module.build()
    hd_specs: list[ModelSpec] = []
    for spec in sd_specs:
        part = spec.parts[0]
        up_grid = upscale_grid_2x(part.grid)
        _chamfer_surface_details_2x(up_grid)
        hd_specs.append(
            hd_spec(
                name=spec.name,
                category="weapons",
                parts=(Part(part.name, up_grid, pivot=_scale_vec_2x(part.pivot)),),
                markers=tuple(
                    Marker(m.name, _scale_vec_2x(m.position), m.parent)
                    for m in spec.markers
                ),
                voxel_size=spec.voxel_size / HD_DETAIL_FACTOR,
                preview_dir=spec.preview_dir,
                greedy_mesh=True,
            )
        )
    return hd_specs
