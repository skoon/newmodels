from types import ModuleType

import pytest

from digest import spec_digest
from models import registry
from models.furniture import (
    bar_stool,
    bathtub,
    bench,
    coffee_table,
    floor_lamp,
    fridge,
    locker,
    mirror_cabinet,
    neon_sign,
    noodle_stand,
    shower_stall,
    sink,
    sofa,
    storage_crate,
    stuffed_chair,
    toilet,
    towel_rack,
    vending_machine,
)
from models.furniture.wear import furniture_variants, wear_rules
from models.vehicles import car, limo, motorcycle, truck, van
from models.vehicles.common import TYRE
from models.people import (
    base_body,
    bouncer_female,
    corp_exec,
    corp_guard_female,
    hooker,
    netrunner_female,
    noodle_vendor_female,
    street_merc,
    street_merc_female,
)
from voxelkit.config import (
    GRID_CELL_VOXELS,
    PERSON_HEIGHT_VOXELS,
    VOXEL_SIZE_M,
    WEAPON_DETAIL_FACTOR,
)
from voxelkit.grid import NEIGHBOR_OFFSETS, VoxelGrid, merge_grids
from voxelkit.model import Marker, ModelSpec, Part, validate_spec
from voxelkit.palette import PALETTE

ALL_SPECS = registry.all_specs()

# Fingerprints of the approved style-test models; refactors must not change them.
APPROVED_DIGESTS = {
    "street_merc": "036ae3aa5ba9fdbc",
    "vending_machine_clean_on": "a986a29cb4bd1d1d",
    "vending_machine_clean_off": "c7102581efa6ef97",
    "vending_machine_worn_on": "8848381cda43b961",
    "vending_machine_worn_off": "afc3d1b89c527a24",
    "kinetic_pistol": "abf13a18bdf3071e",
    "kinetic_pistol_detail": "c102de76d8aa14c9",
}


def _module_id(module: ModuleType) -> str:
    return module.__name__.rsplit(".", 1)[-1]


def _emissive_keys(grid: VoxelGrid) -> set[str]:
    return {key for key in grid.keys_used() if PALETTE[key].emission > 0}


def _is_connected(grid: VoxelGrid) -> bool:
    start = next(iter(grid.items()))[0]
    seen, stack = {start}, [start]
    while stack:
        x, y, z = stack.pop()
        for dx, dy, dz in NEIGHBOR_OFFSETS:
            nxt = (x + dx, y + dy, z + dz)
            if nxt in grid and nxt not in seen:
                seen.add(nxt)
                stack.append(nxt)
    return len(seen) == len(grid)


@pytest.mark.parametrize("spec", ALL_SPECS, ids=lambda spec: spec.name)
def test_spec_is_valid_and_uses_palette_keys(spec: ModelSpec) -> None:
    validate_spec(spec)
    for part in spec.parts:
        assert len(part.grid) > 0
        assert part.grid.keys_used() <= PALETTE.keys()


def test_spec_names_are_unique() -> None:
    names = [spec.name for spec in ALL_SPECS]
    assert len(set(names)) == len(names)


def test_batch_has_expected_model_counts() -> None:
    assert len(registry.PEOPLE) == 12
    assert len(registry.FURNITURE) == 22
    assert len(registry.VEHICLES) == 5
    assert len(registry.WEAPONS) == 4


def test_approved_models_are_unchanged() -> None:
    digests = {spec.name: spec_digest(spec) for spec in ALL_SPECS}
    for name, digest in APPROVED_DIGESTS.items():
        assert digests[name] == digest, name


def test_validate_spec_rejects_unknown_parent() -> None:
    grid = ALL_SPECS[0].parts[0].grid
    spec = ModelSpec("bad", "people", (Part("a", grid, parent="missing"),))
    with pytest.raises(ValueError):
        validate_spec(spec)
    marked = ModelSpec("bad", "people", (Part("a", grid),), (Marker("m", (0, 0, 0), "nope"),))
    with pytest.raises(ValueError):
        validate_spec(marked)


@pytest.mark.parametrize("module", registry.PEOPLE, ids=_module_id)
class TestPeople:
    def test_builds_one_person_on_the_shared_skeleton(self, module: ModuleType) -> None:
        (spec,) = module.build()
        assert spec.category == "people"
        assert {part.name for part in spec.parts} == base_body.SKELETON.keys()
        for part in spec.parts:
            pivot, parent = base_body.SKELETON[part.name]
            assert part.pivot == pivot
            assert part.parent == parent

    def test_stands_on_floor_at_person_height(self, module: ModuleType) -> None:
        body = merge_grids([part.grid for part in module.build()[0].parts])
        lo, hi = body.bounds()
        assert lo[2] == 0
        assert hi[2] - lo[2] + 1 == PERSON_HEIGHT_VOXELS

    def test_is_centered_left_to_right(self, module: ModuleType) -> None:
        body = merge_grids([part.grid for part in module.build()[0].parts])
        lo, hi = body.bounds()
        assert lo[0] + hi[0] + 1 == 0

    def test_parts_do_not_overlap(self, module: ModuleType) -> None:
        parts = module.build()[0].parts
        body = merge_grids([part.grid for part in parts])
        assert len(body) == sum(len(part.grid) for part in parts)

    def test_pivots_sit_inside_or_on_their_part(self, module: ModuleType) -> None:
        for part in module.build()[0].parts:
            lo, hi = part.grid.bounds()
            for axis in range(3):
                assert lo[axis] <= part.pivot[axis] <= hi[axis] + 1

    def test_has_some_glow_but_stays_mostly_unlit(self, module: ModuleType) -> None:
        body = merge_grids([part.grid for part in module.build()[0].parts])
        glowing = sum(1 for _, key in body.items() if PALETTE[key].emission > 0)
        assert 0 < glowing < len(body) * 0.05


def test_people_look_different_from_each_other() -> None:
    digests = {spec_digest(module.build()[0]) for module in registry.PEOPLE}
    assert len(digests) == len(registry.PEOPLE)


def test_merc_has_cyber_eye_and_arm() -> None:
    spec = street_merc.build()[0]
    assert "neon_cyan" in spec.part("head").grid.keys_used()
    assert "neon_cyan" in spec.part("upper_arm_L").grid.keys_used()


FEMALE_MODELS = (
    corp_exec,
    hooker,
    street_merc_female,
    netrunner_female,
    corp_guard_female,
    noodle_vendor_female,
    bouncer_female,
)


@pytest.mark.parametrize("module", FEMALE_MODELS, ids=_module_id)
def test_female_bodies_carry_hair_and_a_bust_step(module: ModuleType) -> None:
    spec = module.build()[0]
    # hair sits one layer behind the skull, the bust one layer in front of the chest
    assert spec.part("head").grid.bounds()[1][1] >= 3
    assert spec.part("torso").grid.bounds()[0][1] == base_body.FRONT - 1


@pytest.mark.parametrize("module", FEMALE_MODELS, ids=_module_id)
def test_female_waist_is_narrower_than_the_hips(module: ModuleType) -> None:
    torso = module.build()[0].part("torso").grid

    def front_width(z: int) -> int:
        xs = [x for (x, y, depth), _ in torso.items() if depth == z and y == base_body.FRONT]
        return max(xs) - min(xs) + 1

    assert front_width(15) < front_width(11)


@pytest.mark.parametrize("module", FEMALE_MODELS, ids=_module_id)
def test_female_bodies_have_heels_a_hip_flare_and_a_narrower_head(
    module: ModuleType,
) -> None:
    spec = module.build()[0]
    for side in ("R", "L"):
        foot = spec.part(f"lower_leg_{side}").grid
        # the arch is open: only the toe and the heel touch the floor
        assert not any(y == 0 and z == 0 for (_, y, z), _ in foot.items())
        assert any(y == 1 and z == 0 for (_, y, z), _ in foot.items())

    right = spec.part("upper_leg_R").grid
    left = spec.part("upper_leg_L").grid
    assert min(x for (x, _, z), _ in right.items() if z == 10) == -5
    assert max(x for (x, _, z), _ in left.items() if z == 10) == 4

    face = [x for (x, y, z), _ in spec.part("head").grid.items()
            if z == 27 and y == base_body.FACE]
    assert max(face) - min(face) + 1 == 6


def test_assemble_rejects_missing_parts() -> None:
    grids = base_body.build_body(street_merc.OUTFIT)
    del grids["head"]
    with pytest.raises(ValueError):
        base_body.assemble("broken", grids)


@pytest.mark.parametrize("module", registry.FURNITURE, ids=_module_id)
class TestFurniture:
    def test_variants_match_power_state(self, module: ModuleType) -> None:
        specs = module.build()
        base = _module_id(module)
        names = {spec.name for spec in specs}
        if _emissive_keys(specs[0].parts[0].grid):
            assert names == {f"{base}_{s}" for s in ("clean_on", "clean_off", "worn_on", "worn_off")}
        else:
            assert names == {f"{base}_clean", f"{base}_worn"}

    def test_fits_its_footprint_on_the_floor(self, module: ModuleType) -> None:
        half_x = module.FOOTPRINT_CELLS[0] * GRID_CELL_VOXELS // 2
        half_y = module.FOOTPRINT_CELLS[1] * GRID_CELL_VOXELS // 2
        for spec in module.build():
            lo, hi = spec.parts[0].grid.bounds()
            assert lo[2] == 0
            assert -half_x <= lo[0] and hi[0] < half_x
            assert -half_y <= lo[1] and hi[1] < half_y

    def test_off_variants_do_not_glow_and_on_variants_do(self, module: ModuleType) -> None:
        for spec in module.build():
            glow = _emissive_keys(spec.parts[0].grid)
            if spec.name.endswith("_off"):
                assert not glow
            if spec.name.endswith("_on"):
                assert glow

    def test_worn_variant_is_stained_and_chipped(self, module: ModuleType) -> None:
        specs = {spec.name: spec.parts[0].grid for spec in module.build()}
        clean = next(grid for name, grid in specs.items() if "_clean" in name)
        worn = next(grid for name, grid in specs.items() if "_worn" in name)
        stains = set().union(*module.WEAR_RULES.stain_map.values())
        assert worn.keys_used() & stains
        assert len(worn) < len(clean)

    def test_build_is_reproducible(self, module: ModuleType) -> None:
        first = [spec_digest(spec) for spec in module.build()]
        assert first == [spec_digest(spec) for spec in module.build()]


def test_vending_machine_backs_onto_cell_edge() -> None:
    for spec in vending_machine.build():
        assert spec.parts[0].grid.bounds()[1][1] == GRID_CELL_VOXELS // 2 - 1


WALL_PIECES = (
    fridge,
    sink,
    toilet,
    shower_stall,
    bathtub,
    mirror_cabinet,
    towel_rack,
    sofa,
    locker,
    neon_sign,
)


@pytest.mark.parametrize("module", WALL_PIECES, ids=_module_id)
def test_wall_pieces_back_onto_cell_edge(module: ModuleType) -> None:
    for spec in module.build():
        assert spec.parts[0].grid.bounds()[1][1] == GRID_CELL_VOXELS // 2 - 1


def test_seating_sits_at_seat_height() -> None:
    assert 0.42 <= stuffed_chair.SEAT_TOP_Z * VOXEL_SIZE_M <= 0.55
    assert 0.40 <= bench.SEAT_TOP_Z * VOXEL_SIZE_M <= 0.50
    assert 0.42 <= sofa.SEAT_TOP_Z * VOXEL_SIZE_M <= 0.55


def test_bathtub_and_sofa_fill_two_cells_edge_to_edge() -> None:
    for module in (bathtub, sofa):
        lo, hi = module.build()[0].parts[0].grid.bounds()
        assert lo[0] == -GRID_CELL_VOXELS and hi[0] == GRID_CELL_VOXELS - 1


def test_bar_stool_is_seat_height() -> None:
    height = bar_stool.build()[0].parts[0].grid.size()[2] * VOXEL_SIZE_M
    assert 0.7 <= height <= 0.85


def test_noodle_stand_serves_at_counter_height_under_a_lit_sign() -> None:
    counter = noodle_stand.COUNTER_TOP_Z * VOXEL_SIZE_M
    assert 0.65 <= counter <= 0.85
    for spec in noodle_stand.build():
        if spec.name.endswith("_off"):
            continue
        grid = spec.parts[0].grid
        sign = {
            grid.get(pos)
            for pos, key in grid.items()
            if pos[2] > noodle_stand.COUNTER_TOP_Z and PALETTE[key].emission > 0
        }
        assert {"neon_magenta", "neon_cyan"} <= sign


def test_furniture_variants_without_emissives_has_no_power_states() -> None:
    grid = VoxelGrid()
    grid.fill_box((0, 0, 0), (5, 5, 5), "steel")
    specs = furniture_variants("crate", grid, wear_rules({"steel": ("rust",)}, stain_count=3))
    assert [spec.name for spec in specs] == ["crate_clean", "crate_worn"]


def _component_count(grid: VoxelGrid, keys: set[str], max_z: int = 1) -> int:
    """How many separate blobs of `keys` sit in the bottom `max_z` layers."""
    cells = {pos for pos, key in grid.items() if key in keys and pos[2] <= max_z}
    seen: set[tuple[int, int, int]] = set()
    count = 0
    for start in cells:
        if start in seen:
            continue
        count += 1
        stack = [start]
        seen.add(start)
        while stack:
            x, y, z = stack.pop()
            for dx, dy, dz in NEIGHBOR_OFFSETS:
                nxt = (x + dx, y + dy, z + dz)
                if nxt in cells and nxt not in seen:
                    seen.add(nxt)
                    stack.append(nxt)
    return count


def _body(spec: ModelSpec) -> VoxelGrid:
    return {part.name: part.grid for part in spec.parts}["body"]


def _vehicle(spec: ModelSpec) -> VoxelGrid:
    """Body and wheels rejoined, for tests about the model as a whole."""
    return merge_grids([part.grid for part in spec.parts])


@pytest.mark.parametrize("module", registry.VEHICLES, ids=_module_id)
class TestVehicles:
    def test_variants_match_power_state(self, module: ModuleType) -> None:
        names = {spec.name for spec in module.build()}
        assert names == {
            f"{_module_id(module)}_{state}"
            for state in ("clean_on", "clean_off", "worn_on", "worn_off")
        }

    def test_fits_its_footprint_on_the_floor(self, module: ModuleType) -> None:
        half_x = module.FOOTPRINT_CELLS[0] * GRID_CELL_VOXELS // 2
        half_y = module.FOOTPRINT_CELLS[1] * GRID_CELL_VOXELS // 2
        for spec in module.build():
            lo, hi = _vehicle(spec).bounds()
            assert lo[2] == 0, "wheels must touch the floor"
            assert -half_x <= lo[0] and hi[0] < half_x
            assert -half_y <= lo[1] and hi[1] < half_y

    def test_lights_switch_off_and_on(self, module: ModuleType) -> None:
        for spec in module.build():
            glow = _emissive_keys(_vehicle(spec))
            assert (not glow) if spec.name.endswith("_off") else glow

    def test_worn_variant_is_stained_and_chipped(self, module: ModuleType) -> None:
        specs = {spec.name: _vehicle(spec) for spec in module.build()}
        clean = next(grid for name, grid in specs.items() if "_clean" in name)
        worn = next(grid for name, grid in specs.items() if "_worn" in name)
        stains = set().union(*module.WEAR_RULES.stain_map.values())
        assert worn.keys_used() & stains
        assert len(worn) < len(clean)

    def test_build_is_reproducible(self, module: ModuleType) -> None:
        assert [spec_digest(spec) for spec in module.build()] == [
            spec_digest(spec) for spec in module.build()
        ]

    def test_each_wheel_is_its_own_part_pivoted_on_its_axle(self, module: ModuleType) -> None:
        for spec in module.build():
            tyres = [part for part in spec.parts if part.name.startswith("wheel_")]
            assert len(tyres) == module.WHEEL_COUNT
            assert {part.parent for part in tyres} == {"body"}
            for part in tyres:
                lo, hi = part.grid.bounds()
                centre = (
                    (lo[0] + hi[0] + 1) / 2,
                    (lo[1] + hi[1] + 1) / 2,
                    (lo[2] + hi[2] + 1) / 2,
                )
                assert part.pivot == centre, "pivot must sit on the axle centre"
                assert lo[2] == 0, "tyres must touch the floor"

    def test_wheels_are_separate_contact_patches(self, module: ModuleType) -> None:
        for spec in module.build():
            tyres = [part.grid for part in spec.parts if part.name.startswith("wheel_")]
            assert sum(_component_count(grid, {TYRE}) for grid in tyres) == module.WHEEL_COUNT

    def test_body_never_overlaps_a_tyre(self, module: ModuleType) -> None:
        for spec in module.build():
            body = {pos for pos, _ in _body(spec).items()}
            for part in spec.parts:
                if part.name.startswith("wheel_"):
                    assert not body & {pos for pos, _ in part.grid.items()}

    def test_is_longer_than_a_person_is_tall(self, module: ModuleType) -> None:
        length = _vehicle(module.build()[0]).size()[1] * VOXEL_SIZE_M
        assert length >= PERSON_HEIGHT_VOXELS * VOXEL_SIZE_M


@pytest.mark.parametrize("module", registry.WEAPONS, ids=_module_id)
class TestWeapons:
    def test_builds_held_and_detail_versions(self, module: ModuleType) -> None:
        held, detail = module.build()
        assert held.name == _module_id(module)
        assert detail.name == f"{held.name}_detail"
        assert held.voxel_size == VOXEL_SIZE_M
        assert detail.voxel_size == pytest.approx(VOXEL_SIZE_M / WEAPON_DETAIL_FACTOR)

    def test_both_scales_have_same_real_length(self, module: ModuleType) -> None:
        held, detail = module.build()
        held_len = held.parts[0].grid.size()[1] * held.voxel_size
        detail_len = detail.parts[0].grid.size()[1] * detail.voxel_size
        assert held_len == pytest.approx(detail_len)

    def test_detail_length_is_in_range(self, module: ModuleType) -> None:
        assert 48 <= module.build()[1].parts[0].grid.size()[1] <= 64

    def test_single_connected_mesh(self, module: ModuleType) -> None:
        for spec in module.build():
            assert len(spec.parts) == 1
            assert _is_connected(spec.parts[0].grid)

    def test_muzzle_marker_is_at_barrel_front(self, module: ModuleType) -> None:
        for spec in module.build():
            (muzzle,) = spec.markers
            lo, hi = spec.parts[0].grid.bounds()
            assert muzzle.name == "muzzle"
            assert muzzle.position[1] == lo[1] == 0
            assert lo[2] <= muzzle.position[2] <= hi[2] + 1

    def test_grip_pivot_is_in_lower_rear(self, module: ModuleType) -> None:
        for spec in module.build():
            part = spec.parts[0]
            lo, hi = part.grid.bounds()
            assert part.pivot[1] > (lo[1] + hi[1] + 1) / 2
            assert part.pivot[2] < (lo[2] + hi[2] + 1) / 2
