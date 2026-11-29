"""Tests for the Voxel Retro-Futuristic theme packet and its models."""

import pytest

from themes import get_theme, list_themes
from themes.retro import details
from themes.retro.models.registry import ASSETS, info_for
from themes.retro.palette import PALETTE, SHADE_RAMPS
from themes.retro.theme import RETRO_THEME
from voxelkit.grid import VoxelGrid, merge_grids
from voxelkit.mesher import build_mesh
from voxelkit.model import ModelSpec
from voxelkit.palette import validate_palette
from voxelkit.shade import validate_shade_ramps

EXPECTED_BASE_IDS: set[str] = {
    "floor_plate",
    "floor_grate",
    "floor_hazard_edge",
    "wall_straight",
    "wall_post",
    "wall_end",
    "wall_corner",
    "wall_t",
    "wall_cross",
    "wall_straight_cables",
    "door_blast",
    "door_blast_locked",
    "door_airlock",
    "stairs",
    "pillar",
    "crt_terminal",
    "crate_small",
    "server_rack",
    "control_panel",
    "gas_canisters",
    "crate_large",
    "crate_stack",
    "pipe_run_straight",
    "pipe_run_corner",
    "cable_tray",
    "floor_vent",
    "soldier",
    "engineer",
    "medic",
    "spider_drone",
    "security_bot",
    "wall_turret",
    "rivet_pistol",
    "plasma_rifle",
    "arc_thrower",
    "medkit",
    "stim_injector",
    "keycard_red",
    "keycard_blue",
    "keycard_yellow",
    "scrap_pile",
    "frag_grenade",
    "deploy_turret",
    "repair_drone",
    "emp_mine",
    "toxin_dart",
    "armor_plate",
    # M2a
    "quartermaster",
    "dock_worker",
    "station_doctor",
    "grappler",
    "scatter_cannon",
    "data_tape",
    "robot_arm",
    "cargo_crane",
    "vending_machine",
    "bunk",
    "locker",
    "med_station",
    "cryo_pod",
    "hazard_barrier",
    # Room props & Space-Corp office furniture
    "workstation_desk",
    "workstation_engineering",
    "workstation_compact",
    "shelf_utility",
    "shelf_office_wall",
    "shelf_archive",
    "sensor_radar_console",
    "sensor_spectrum_rack",
    "sensor_holo_pedestal",
    "office_sofa_curved",
    "office_chair_pod",
    "office_chair_swivel",
    "office_chair_task",
    "office_table_coffee",
    "office_table_conference",
    "office_credenza",
    "office_lamp_floor",
    "office_planter_pod",
    "office_divider_screen",
}

RETRO_SPECS = RETRO_THEME.all_hd_specs()
SPEC_IDS = [spec.name for spec in RETRO_SPECS]

MAX_VOXELS = 300_000
MAX_QUADS = 60_000


def _merged(spec: ModelSpec) -> VoxelGrid:
    return merge_grids([part.grid for part in spec.parts])


def test_retro_theme_discoverable() -> None:
    assert "retro" in list_themes()
    assert get_theme("retro") is RETRO_THEME


def test_palette_and_ramps_valid() -> None:
    validate_palette(PALETTE)
    validate_shade_ramps(SHADE_RAMPS, PALETTE)


def test_every_ramp_base_is_in_palette() -> None:
    assert set(SHADE_RAMPS) <= set(PALETTE)


def test_hazard_stripes_alternate() -> None:
    grid = VoxelGrid()
    grid.fill_box((0, 0, 0), (15, 0, 0), "hull")
    details.hazard_stripes(grid, (0, 0, 0), (15, 0, 0), period=8)
    row = [grid.get((x, 0, 0)) for x in range(16)]
    assert set(row) == {"hazard_yellow", "hazard_black"}
    for x in range(8):
        assert row[x] == row[x + 8]
    for x in range(4):
        assert row[x] != row[x + 4]


def test_hazard_stripes_only_recolour_existing_voxels() -> None:
    grid = VoxelGrid({(0, 0, 0): "hull"})
    details.hazard_stripes(grid, (0, 0, 0), (7, 7, 7))
    assert len(grid) == 1


def test_panel_seams_recess_face() -> None:
    grid = VoxelGrid()
    grid.fill_box((0, 0, 0), (15, 3, 15), "hull")
    details.panel_seams(grid, (0, 0, 0), (15, 3, 15), spacing=8, axis_face="-y")
    assert (8, 0, 4) not in grid
    assert grid.get((8, 1, 4)) == "hull_dark"
    assert grid.get((4, 0, 4)) == "hull"


def test_rivet_row_spacing() -> None:
    grid = VoxelGrid()
    details.rivet_row(grid, (0, 0, 0), (12, 0, 0), every=4)
    assert sorted(p for p, _ in grid.items()) == [(0, 0, 0), (4, 0, 0), (8, 0, 0), (12, 0, 0)]
    assert grid.keys_used() == {"rust_dark"}


def test_rivet_row_rejects_diagonal() -> None:
    with pytest.raises(ValueError, match="axis-aligned"):
        details.rivet_row(VoxelGrid(), (0, 0, 0), (4, 4, 0), every=2)


def test_crt_screen_has_border_and_text() -> None:
    grid = VoxelGrid()
    details.crt_screen(grid, (0, 0, 0), (15, 1, 11), facing="-y", seed=4)
    keys = grid.keys_used()
    assert {"bezel", "crt_green_dim", "crt_green"} <= keys
    assert grid.get((0, 0, 0)) == "bezel"
    assert grid.get((15, 0, 11)) == "bezel"


def test_led_grid_uses_only_given_keys() -> None:
    grid = VoxelGrid()
    grid.fill_box((0, 0, 0), (9, 1, 9), "hull")
    details.led_grid(grid, (0, 0, 0), (9, 1, 9), facing="-y", seed=2, keys=("led_red", "led_green"))
    front = {grid.get((x, 0, z)) for x in range(10) for z in range(10)}
    assert front <= {"hull", "led_red", "led_green"}
    assert front & {"led_red", "led_green"}


def test_info_for_matches_longest_prefix() -> None:
    for base_id in ASSETS:
        assert info_for(f"{base_id}_worn_on").id == base_id
        assert info_for(base_id).id == base_id


def test_info_for_unknown_raises() -> None:
    with pytest.raises(KeyError):
        info_for("no_such_model_clean")


def test_registry_matches_expected() -> None:
    assert set(ASSETS) == EXPECTED_BASE_IDS


@pytest.mark.parametrize("spec", RETRO_SPECS, ids=SPEC_IDS)
def test_spec_keys_in_palette(spec: ModelSpec) -> None:
    assert _merged(spec).keys_used() <= set(PALETTE)


@pytest.mark.parametrize("spec", RETRO_SPECS, ids=SPEC_IDS)
def test_spec_has_no_unshaded_ramp_base(spec: ModelSpec) -> None:
    assert not (_merged(spec).keys_used() & set(SHADE_RAMPS))


@pytest.mark.parametrize("spec", RETRO_SPECS, ids=SPEC_IDS)
def test_spec_has_asset_info(spec: ModelSpec) -> None:
    info = info_for(spec.name)
    assert spec.category == info.category


@pytest.mark.parametrize("spec", RETRO_SPECS, ids=SPEC_IDS)
def test_spec_within_budget(spec: ModelSpec) -> None:
    voxels = sum(len(part.grid) for part in spec.parts)
    quads = sum(len(build_mesh(part.grid, greedy=True).faces) for part in spec.parts)
    assert voxels <= MAX_VOXELS, f"{spec.name}: {voxels} voxels"
    assert quads <= MAX_QUADS, f"{spec.name}: {quads} quads"


def test_theme_manifest_provider_defaults_to_none() -> None:
    assert get_theme("cyberpunk").manifest_provider is None
    assert RETRO_THEME.manifest_provider is not None


@pytest.mark.parametrize("spec", RETRO_SPECS, ids=SPEC_IDS)
def test_manifest_builds_for_every_retro_spec(spec: ModelSpec) -> None:
    assert RETRO_THEME.manifest_provider is not None
    data = RETRO_THEME.manifest_provider(spec)
    assert data["id"] == spec.name
    assert data["theme"] == "retro"


def _specs_where(predicate) -> list[ModelSpec]:  # type: ignore[no-untyped-def]
    return [spec for spec in RETRO_SPECS if predicate(spec)]


FLOOR_SPECS = _specs_where(
    lambda s: s.category == "tiles" and info_for(s.name).id.startswith("floor_")
)
WALL_SPECS = _specs_where(
    lambda s: s.category == "tiles" and info_for(s.name).id.startswith("wall_")
)
PROP_SPECS = _specs_where(lambda s: s.category == "props")


@pytest.mark.parametrize("spec", FLOOR_SPECS, ids=[s.name for s in FLOOR_SPECS])
def test_floor_top_is_zero(spec: ModelSpec) -> None:
    lo, hi = _merged(spec).bounds()
    assert (lo[2], hi[2]) == (-4, -1)


@pytest.mark.parametrize("spec", WALL_SPECS, ids=[s.name for s in WALL_SPECS])
def test_wall_height(spec: ModelSpec) -> None:
    lo, hi = _merged(spec).bounds()
    assert (lo[2], hi[2]) == (0, 95)


@pytest.mark.parametrize("spec", PROP_SPECS, ids=[s.name for s in PROP_SPECS])
def test_props_rest_on_floor(spec: ModelSpec) -> None:
    lo, _ = _merged(spec).bounds()
    assert lo[2] == 0


def test_look_target_ids_present() -> None:
    assert {"floor_plate", "wall_straight", "crt_terminal", "crate_small"} <= set(ASSETS)
    assert FLOOR_SPECS and WALL_SPECS and PROP_SPECS


def test_crt_terminal_has_screen_light() -> None:
    info = ASSETS["crt_terminal"]
    assert [light.marker for light in info.lights] == ["light_screen"]
    for spec in RETRO_SPECS:
        if info_for(spec.name).id == "crt_terminal":
            assert "light_screen" in {m.name for m in spec.markers}
            break
    else:
        pytest.fail("crt_terminal specs missing")


def test_crt_terminal_has_power_variants() -> None:
    names = {s.name for s in RETRO_SPECS if info_for(s.name).id == "crt_terminal"}
    assert names == {f"crt_terminal_{v}" for v in ("clean_on", "clean_off", "worn_on", "worn_off")}


def _ramp_channel_spread(hexes: tuple[str, ...]) -> int:
    channels = [[int(h[i : i + 2], 16) for h in hexes] for i in (1, 3, 5)]
    return max(max(c) - min(c) for c in channels)


def test_shade_ramps_are_subtle() -> None:
    for base, shades in SHADE_RAMPS.items():
        hexes = tuple(PALETTE[s].hex for s in shades)
        assert _ramp_channel_spread(hexes) <= 24, base


@pytest.mark.parametrize("spec", [s for s in RETRO_SPECS if "_clean" in s.name], ids=lambda s: s.name)
def test_clean_variants_use_only_middle_shades(spec: ModelSpec) -> None:
    used = _merged(spec).keys_used()
    for base, shades in SHADE_RAMPS.items():
        if len(shades) > 2:
            assert not used & {shades[0], shades[-1]}, (spec.name, base)


def test_retro_wear_is_light() -> None:
    from themes.retro.wear import retro_wear_rules

    rules = retro_wear_rules()
    assert rules.stain_count <= 14
    assert rules.chip_chance <= 0.015


# --- Task 6: station tileset ---------------------------------------------------------

HALF = 32
CORE = 16
PROUD_MAX = 4  # plinth, rivets, pipes and cables may stand this far proud of a wall face
SIDES = ("+X", "-X", "+Y", "-Y")
TILE_SPECS = _specs_where(lambda s: s.category == "tiles")
DOOR_SPECS = _specs_where(lambda s: info_for(s.name).rig == "door")


def _specs_for(base_id: str) -> list[ModelSpec]:
    return [s for s in RETRO_SPECS if info_for(s.name).id == base_id]


def _clean(base_id: str) -> ModelSpec:
    return next(s for s in _specs_for(base_id) if "_clean" in s.name and not s.name.endswith("_off"))


def _edge_column(side: str, a: int, z: int) -> tuple[int, int, int]:
    return {
        "+X": (HALF - 1, a, z),
        "-X": (-HALF, a, z),
        "+Y": (a, HALF - 1, z),
        "-Y": (a, -HALF, z),
    }[side]


@pytest.mark.parametrize("spec", WALL_SPECS, ids=[s.name for s in WALL_SPECS])
def test_wall_arms_reach_cell_edge(spec: ModelSpec) -> None:
    info = info_for(spec.name)
    grid = _merged(spec)
    lo, hi = grid.bounds()
    reach = {
        "+X": hi[0] - (CORE - 1),
        "-X": -CORE - lo[0],
        "+Y": hi[1] - (CORE - 1),
        "-Y": -CORE - lo[1],
    }
    for side in SIDES:
        if side in info.connects:
            assert reach[side] == HALF - CORE, (spec.name, side)
            if "_worn" in spec.name:
                continue  # wear may chip a voxel on the join face; clean pieces must be solid
            # the arm's whole cross-section (inside the face layers) meets the cell edge
            missing = [
                (a, z)
                for a in range(-CORE + 1, CORE - 1)
                for z in range(0, 96)
                if _edge_column(side, a, z) not in grid
            ]
            assert not missing, (spec.name, side, missing[:5])
        else:
            assert reach[side] <= PROUD_MAX, (spec.name, side, reach[side])


def test_wall_connects_match_plan() -> None:
    expected = {
        "wall_straight": {"+X", "-X"},
        "wall_post": set(),
        "wall_end": {"+X"},
        "wall_corner": {"+X", "+Y"},
        "wall_t": {"+X", "-X", "+Y"},
        "wall_cross": {"+X", "-X", "+Y", "-Y"},
        "wall_straight_cables": {"+X", "-X"},
    }
    assert {k: set(ASSETS[k].connects) for k in expected} == expected


def test_build_wall_rejects_unknown_side() -> None:
    from themes.retro.models.tiles._wall import build_wall

    with pytest.raises(ValueError, match="connects"):
        build_wall(("+Z",))


def test_wall_cables_present() -> None:
    keys = _merged(_clean("wall_straight_cables")).keys_used()
    assert {"cable_black", "cable_red", "cable_yellow"} <= keys


@pytest.mark.parametrize("spec", TILE_SPECS, ids=[s.name for s in TILE_SPECS])
def test_tiles_inside_cell(spec: ModelSpec) -> None:
    for part in spec.parts:
        lo, hi = part.grid.bounds()
        assert lo[0] >= -HALF and lo[1] >= -HALF, (spec.name, part.name, lo)
        assert hi[0] <= HALF - 1 and hi[1] <= HALF - 1, (spec.name, part.name, hi)


@pytest.mark.parametrize("spec", DOOR_SPECS, ids=[s.name for s in DOOR_SPECS])
def test_door_parts(spec: ModelSpec) -> None:
    names = [p.name for p in spec.parts]
    assert "frame" in names
    leaves = [p for p in spec.parts if p.name.startswith("leaf")]
    assert leaves, spec.name
    for leaf in leaves:
        lo, hi = leaf.grid.bounds()
        px, py, pz = leaf.pivot
        assert pz == 0, (spec.name, leaf.name)
        assert lo[0] <= px <= hi[0] + 1 and lo[1] <= py <= hi[1] + 1, (spec.name, leaf.name)
        assert leaf.parent == "frame"
    assert "light_status" in {m.name for m in spec.markers}


def test_door_ids_have_door_rig_and_cell_footprint() -> None:
    for door_id in ("door_blast", "door_blast_locked", "door_airlock"):
        info = ASSETS[door_id]
        assert info.rig == "door"
        assert info.footprint_cells == (1, 1)
        assert set(info.connects) == {"+X", "-X"}
        assert [light.marker for light in info.lights] == ["light_status"]


def test_door_leaves_fill_the_opening() -> None:
    spec = _clean("door_blast")
    leaves = merge_grids([p.grid for p in spec.parts if p.name.startswith("leaf")])
    for x in range(-20, 20):
        for z in range(0, 72):
            assert any((x, y, z) in leaves for y in range(-4, 4)), (x, z)
    frame = next(p.grid for p in spec.parts if p.name == "frame")
    assert not any((x, y, z) in frame for x in range(-20, 20) for y in range(-18, 18) for z in (0, 40, 71))


def test_blast_door_status_led_colours() -> None:
    assert "led_green" in _merged(_clean("door_blast")).keys_used()
    assert "led_red" not in _merged(_clean("door_blast")).keys_used()
    assert "led_red" in _merged(_clean("door_blast_locked")).keys_used()


def test_airlock_leaf_has_window() -> None:
    leaf = next(p.grid for p in _clean("door_airlock").parts if p.name == "leaf")
    assert "glass_dark" in leaf.keys_used()
    assert "led_amber" in _merged(_clean("door_airlock")).keys_used()


def test_stairs_rise_one_step() -> None:
    grid = _merged(_clean("stairs"))
    lo, hi = grid.bounds()
    assert lo[2] == 0
    assert hi[2] in (31, 32)
    tops = [max(z for (x, y, z), _ in grid.items() if x == 0 and y == yy) for yy in range(-HALF, HALF)]
    assert tops == sorted(tops), "steps must rise toward +Y"
    assert tops[-1] >= 31 and tops[0] <= 4
    assert "hazard_black" in grid.keys_used()


def test_grate_has_gaps() -> None:
    grid = _merged(_clean("floor_grate"))
    inner = [(x, y) for x in range(-27, 27) for y in range(-27, 27)]
    assert any((x, y, -1) not in grid for x, y in inner)
    assert any(grid.get((x, y, -4)) == "subfloor" for x, y in inner)


def test_floor_hazard_edge_band_on_minus_y() -> None:
    grid = _merged(_clean("floor_hazard_edge"))
    band = {grid.get((x, y, -1)) for x in range(-30, 30) for y in range(-31, -24)}
    assert "hazard_black" in band
    rest = {grid.get((x, y, -1)) for x in range(-30, 30) for y in range(-20, 30)}
    assert "hazard_black" not in rest


def test_pillar_shape() -> None:
    grid = _merged(_clean("pillar"))
    lo, hi = grid.bounds()
    assert (lo[2], hi[2]) == (0, 95)

    def width_at(z: int) -> int:
        xs = [x for (x, y, zz), _ in grid.items() if zz == z and y == 5]
        return max(xs) - min(xs) + 1

    assert width_at(2) > width_at(48) >= 24
    assert width_at(93) > width_at(48)


# --- Task 7: station props -------------------------------------------------------------

WALL_MOUNTED_SPECS = _specs_where(lambda s: info_for(s.name).mount == "wall")
CONNECTED_PROP_SPECS = _specs_where(lambda s: s.category == "props" and info_for(s.name).connects)
LIT_SPECS = _specs_where(lambda s: bool(info_for(s.name).lights))


def test_wall_mounted_assets_exist() -> None:
    assert {info_for(s.name).id for s in WALL_MOUNTED_SPECS} >= {"control_panel"}


@pytest.mark.parametrize("spec", WALL_MOUNTED_SPECS, ids=[s.name for s in WALL_MOUNTED_SPECS])
def test_wall_mounted_backs_flush(spec: ModelSpec) -> None:
    _, hi = _merged(spec).bounds()
    assert hi[1] == HALF - 1, spec.name


@pytest.mark.parametrize("spec", LIT_SPECS, ids=[s.name for s in LIT_SPECS])
def test_lights_match_markers(spec: ModelSpec) -> None:
    markers = {m.name for m in spec.markers}
    for light in info_for(spec.name).lights:
        assert light.marker in markers, (spec.name, light.marker)


def test_prop_lights_match_plan() -> None:
    assert [lt.marker for lt in ASSETS["server_rack"].lights] == ["light_leds"]
    assert [lt.marker for lt in ASSETS["control_panel"].lights] == ["light_panel"]
    assert ASSETS["server_rack"].lights[0].color_hex == PALETTE["led_amber"].hex
    assert ASSETS["control_panel"].lights[0].color_hex == PALETTE["led_cyan"].hex


def test_connected_prop_ids() -> None:
    expected = {
        "pipe_run_straight": {"+X", "-X"},
        "pipe_run_corner": {"+X", "+Y"},
        "cable_tray": {"+X", "-X"},
    }
    assert {k: set(ASSETS[k].connects) for k in expected} == expected


@pytest.mark.parametrize("spec", CONNECTED_PROP_SPECS, ids=[s.name for s in CONNECTED_PROP_SPECS])
def test_connected_props_reach_edges(spec: ModelSpec) -> None:
    info = info_for(spec.name)
    grid = _merged(spec)
    lo, hi = grid.bounds()
    at_edge = {"+X": hi[0] == HALF - 1, "-X": lo[0] == -HALF, "+Y": hi[1] == HALF - 1, "-Y": lo[1] == -HALF}
    for side in SIDES:
        assert at_edge[side] == (side in info.connects), (spec.name, side)


def _edge_profile(grid: VoxelGrid, side: str) -> set[tuple[int, int]]:
    """(cross-axis, z) cells occupied on the given cell-edge plane."""
    if side in ("+X", "-X"):
        x = HALF - 1 if side == "+X" else -HALF
        return {(y, z) for (xx, y, z), _ in grid.items() if xx == x}
    y = HALF - 1 if side == "+Y" else -HALF
    return {(x, z) for (x, yy, z), _ in grid.items() if yy == y}


def test_pipe_runs_line_up_across_joins() -> None:
    straight = _merged(_clean("pipe_run_straight"))
    corner = _merged(_clean("pipe_run_corner"))
    assert _edge_profile(straight, "+X") == _edge_profile(straight, "-X")
    assert _edge_profile(corner, "+X") == _edge_profile(straight, "+X")
    # a straight run rotated so (x, y) -> (y, -x - 1) runs along Y and its +X edge lands on the
    # next cell's -Y edge with the same cross-axis coordinates, so the profiles match directly
    assert _edge_profile(corner, "+Y") == _edge_profile(straight, "+X")


def test_cable_tray_profile_tiles() -> None:
    tray = _merged(_clean("cable_tray"))
    assert _edge_profile(tray, "+X") == _edge_profile(tray, "-X")
    _, hi = tray.bounds()
    assert hi[2] <= 6


def test_build_crate_matches_crate_small() -> None:
    from themes.retro.models.props import crate_small
    from themes.retro.models.props._crate import build_crate

    assert sorted(build_crate(24).items()) == sorted(crate_small.build_clean().items())


def test_crate_large_is_44_cubed() -> None:
    lo, hi = _merged(_clean("crate_large")).bounds()
    assert tuple(h - l + 1 for l, h in zip(lo, hi)) >= (44, 44, 44)
    assert tuple(h - l + 1 for l, h in zip(lo, hi)) <= (46, 46, 44)


def test_crate_stack_inside_one_cell() -> None:
    grid = _merged(_clean("crate_stack"))
    lo, hi = grid.bounds()
    assert lo[0] >= -HALF and lo[1] >= -HALF and hi[0] < HALF and hi[1] < HALF
    assert hi[2] > 44  # a small crate sits on the large one


def test_floor_vent_is_two_voxels_tall() -> None:
    grid = _merged(_clean("floor_vent"))
    lo, hi = grid.bounds()
    assert (lo[2], hi[2]) == (0, 1)
    assert "subfloor" in grid.keys_used()
    assert {"led_red", "led_red_off"} & grid.keys_used()


def test_gas_canisters_have_gauge_and_valves() -> None:
    keys = _merged(_clean("gas_canisters")).keys_used()
    assert "led_amber" in keys and "hazard_black" in keys
    assert any(k.startswith("rust_dark") for k in keys)


def test_server_rack_and_panel_sizes() -> None:
    lo, hi = _merged(_clean("server_rack")).bounds()
    assert (hi[0] - lo[0] + 1, hi[1] - lo[1] + 1, hi[2] - lo[2] + 1) == (40, 28, 80)
    lo, hi = _merged(_clean("control_panel")).bounds()
    assert (hi[0] - lo[0] + 1, hi[2] - lo[2] + 1) == (48, 72)
    assert hi[1] - lo[1] + 1 <= 22
    keys = _merged(_clean("control_panel")).keys_used()
    leds = {"led_red", "led_amber", "led_green", "led_cyan", "led_magenta", "led_blue"}
    assert leds <= keys
    assert "crt_green" in keys


# --- Task 8: HD humanoid template and player classes -----------------------------------

CHARACTER_IDS = ("soldier", "engineer", "medic")
CHARACTER_SPECS = _specs_where(lambda s: s.category == "characters")
RIGGED_SPECS = _specs_where(lambda s: s.category in ("characters", "enemies"))


def test_skeleton_mirrors() -> None:
    from themes.retro.templates.hd_body import SKELETON

    for name, (pivot, parent) in SKELETON.items():
        if name.endswith("_r"):
            mirror_pivot, mirror_parent = SKELETON[name[:-2] + "_l"]
            assert mirror_pivot == (-pivot[0], pivot[1], pivot[2]), name
            expected_parent = parent[:-2] + "_l" if parent and parent.endswith("_r") else parent
            assert mirror_parent == expected_parent, name


def test_skeleton_covers_humanoid_parts() -> None:
    from themes.retro.templates.hd_body import SKELETON
    from voxelkit.manifest import HUMANOID_PARTS

    assert set(SKELETON) == set(HUMANOID_PARTS)


def test_body_parts_mirror_voxels() -> None:
    from themes.retro.templates.hd_body import Outfit, build_body

    outfit = Outfit("suit_orange", "hull_dark", "rubber", "rubber", "dome_cyan")
    body = build_body(outfit)
    for name in body:
        if name.endswith("_r"):
            right = {(-1 - x, y, z) for (x, y, z), _ in body[name].items()}
            left = {pos for pos, _ in body[name[:-2] + "_l"].items()}
            assert right == left, name


@pytest.mark.parametrize("spec", RIGGED_SPECS, ids=[s.name for s in RIGGED_SPECS])
def test_child_pivot_inside_parent(spec: ModelSpec) -> None:
    parts = {p.name: p for p in spec.parts}
    for part in spec.parts:
        if part.parent is None:
            continue
        lo, hi = parts[part.parent].grid.bounds()
        for axis in range(3):
            assert lo[axis] - 1 <= part.pivot[axis] <= hi[axis] + 2, (spec.name, part.name, axis)


@pytest.mark.parametrize("spec", CHARACTER_SPECS, ids=[s.name for s in CHARACTER_SPECS])
def test_character_height(spec: ModelSpec) -> None:
    lo, hi = _merged(spec).bounds()
    assert lo[2] == 0
    assert 63 <= hi[2] <= 68


@pytest.mark.parametrize("spec", CHARACTER_SPECS, ids=[s.name for s in CHARACTER_SPECS])
def test_characters_have_hand_markers(spec: ModelSpec) -> None:
    markers = {m.name: m for m in spec.markers}
    assert markers["hand_r"].parent == "forearm_r"
    assert markers["hand_l"].parent == "forearm_l"
    assert markers["hand_l"].position[0] == -markers["hand_r"].position[0]


def test_characters_have_only_clean_and_worn() -> None:
    for char_id in CHARACTER_IDS:
        names = sorted(s.name for s in _specs_for(char_id))
        assert names == [f"{char_id}_clean", f"{char_id}_worn"]


def test_character_infos() -> None:
    domes = {"soldier": "dome_cyan", "engineer": "dome_amber", "medic": "dome_green"}
    for char_id, dome in domes.items():
        info = ASSETS[char_id]
        assert (info.act, info.category, info.rig) == ("shared", "characters", "humanoid")
        assert [lt.marker for lt in info.lights] == ["light_dome"]
        assert info.lights[0].color_hex == PALETTE[dome].hex
        assert dome in _merged(_clean(char_id)).keys_used()


def test_class_signature_details() -> None:
    soldier = _merged(_clean("soldier")).keys_used()
    assert "led_cyan" in soldier and "hazard_black" in soldier
    engineer = _merged(_clean("engineer")).keys_used()
    assert "hazard_black" in engineer and any(k.startswith("suit_yellow") for k in engineer)
    medic = _merged(_clean("medic")).keys_used()
    assert {"medical_red", "toxin_green", "suit_teal"} <= medic


def test_dome_helmet_rim_and_extent() -> None:
    from themes.retro.templates.hd_body import add_dome_helmet

    head = VoxelGrid()
    head.fill_box((-5, -5, 52), (4, 4, 63), "skin_mid")
    add_dome_helmet(head, "dome_cyan", "hull_dark")
    lo, hi = head.bounds()
    assert hi[2] <= 68
    assert "dome_cyan" in head.keys_used()
    assert {head.get((x, y, 52)) for x in range(-8, 8) for y in range(-8, 8)} >= {"hull_dark"}


@pytest.mark.parametrize("spec", CHARACTER_SPECS, ids=[s.name for s in CHARACTER_SPECS])
def test_character_lights_never_die_in_wear(spec: ModelSpec) -> None:
    assert not any(k.endswith("_off") for k in _merged(spec).keys_used()), spec.name


def test_retro_wear_dead_chance_configurable() -> None:
    from themes.retro.wear import retro_wear_rules

    assert retro_wear_rules(dead_chance=0.0).dead_chance == 0.0


MULTI_PART_SPECS = _specs_where(lambda s: len(s.parts) > 1)


@pytest.mark.parametrize("spec", MULTI_PART_SPECS, ids=[s.name for s in MULTI_PART_SPECS])
def test_parts_do_not_overlap(spec: ModelSpec) -> None:
    total = sum(len(p.grid) for p in spec.parts)
    assert len(_merged(spec)) == total, spec.name


# --- Task 9: station enemies -----------------------------------------------------------

ENEMY_IDS = ("spider_drone", "security_bot", "wall_turret")


def test_enemy_infos() -> None:
    rigs = {"spider_drone": "multileg", "security_bot": "humanoid", "wall_turret": "turret"}
    for enemy_id, rig in rigs.items():
        info = ASSETS[enemy_id]
        assert (info.act, info.category, info.rig) == ("station", "enemies", rig)
        assert info.footprint_cells == (1, 1)
    assert ASSETS["wall_turret"].mount == "wall"


def test_enemies_have_only_clean_and_worn() -> None:
    for enemy_id in ENEMY_IDS:
        names = sorted(s.name for s in _specs_for(enemy_id))
        assert names == [f"{enemy_id}_clean", f"{enemy_id}_worn"]


def test_multileg_part_names() -> None:
    spec = _clean("spider_drone")
    parts = {p.name: p for p in spec.parts}
    legs = [f"leg_{c}_{s}" for c in ("fl", "fr", "bl", "br") for s in ("upper", "lower")]
    assert set(parts) == {"body", *legs}
    assert parts["body"].parent is None
    assert abs(parts["body"].pivot[2] - 18) <= 1
    for corner in ("fl", "fr", "bl", "br"):
        assert parts[f"leg_{corner}_upper"].parent == "body"
        assert parts[f"leg_{corner}_lower"].parent == f"leg_{corner}_upper"
    assert "muzzle" in {m.name for m in spec.markers}
    lo, hi = _merged(spec).bounds()
    assert lo[2] == 0 and 26 <= hi[2] <= 34
    assert "eye_red" in _merged(spec).keys_used()


def test_spider_legs_reach_the_floor() -> None:
    spec = _clean("spider_drone")
    for part in spec.parts:
        if part.name.endswith("_lower"):
            lo, _ = part.grid.bounds()
            assert lo[2] == 0, part.name


def test_turret_parts_and_muzzles() -> None:
    spec = _clean("wall_turret")
    parts = {p.name: p for p in spec.parts}
    assert set(parts) == {"base", "yaw", "barrels"}
    assert parts["yaw"].parent == "base" and parts["barrels"].parent == "yaw"
    base_lo, base_hi = parts["base"].grid.bounds()
    assert tuple(h - l + 1 for l, h in zip(base_lo, base_hi)) == (24, 8, 24)
    assert base_hi[1] == HALF - 1
    markers = {m.name: m for m in spec.markers}
    assert {"muzzle_l", "muzzle_r"} <= set(markers)
    assert markers["muzzle_l"].position[0] == -markers["muzzle_r"].position[0]
    for name in ("muzzle_l", "muzzle_r"):
        assert markers[name].position[1] < parts["yaw"].pivot[1]
    assert "led_red" in _merged(spec).keys_used()


def test_security_bot_is_a_humanoid_robot() -> None:
    from voxelkit.manifest import HUMANOID_PARTS

    spec = _clean("security_bot")
    assert {p.name for p in spec.parts} == set(HUMANOID_PARTS)
    keys = _merged(spec).keys_used()
    assert "eye_red" in keys and "hazard_black" in keys
    assert not any(k.startswith("skin") for k in keys)
    assert "light_lamp" in {m.name for m in spec.markers}
    assert {m.name for m in spec.markers} >= {"hand_r", "hand_l"}


# --- Task 10: weapons --------------------------------------------------------------------

WEAPON_LENGTHS = {
    "rivet_pistol": (10, 16),
    "plasma_rifle": (32, 40),
    "arc_thrower": (24, 32),
    "scatter_cannon": (20, 28),  # M2a: short and wide
}
WEAPON_SPECS = _specs_where(lambda s: s.category == "weapons")


def test_weapon_infos() -> None:
    for weapon_id in WEAPON_LENGTHS:
        info = ASSETS[weapon_id]
        assert (info.act, info.category, info.footprint_cells) == ("shared", "weapons", None)
        names = sorted(s.name for s in _specs_for(weapon_id))
        assert names == [f"{weapon_id}_clean", f"{weapon_id}_worn"]


@pytest.mark.parametrize("spec", WEAPON_SPECS, ids=[s.name for s in WEAPON_SPECS])
def test_weapons_have_muzzle_forward(spec: ModelSpec) -> None:
    muzzles = [m for m in spec.markers if m.name == "muzzle"]
    assert len(muzzles) == 1, spec.name
    assert muzzles[0].position[1] < 0
    lo, _ = _merged(spec).bounds()
    assert muzzles[0].position[1] <= lo[1] + 1  # at the barrel tip


@pytest.mark.parametrize("spec", WEAPON_SPECS, ids=[s.name for s in WEAPON_SPECS])
def test_weapon_grip_at_origin(spec: ModelSpec) -> None:
    grid = _merged(spec)
    near = [(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1)]
    assert any(pos in grid for pos in near), spec.name
    assert len(spec.parts) == 1 and spec.parts[0].pivot == (0.0, 0.0, 0.0)


@pytest.mark.parametrize("spec", WEAPON_SPECS, ids=[s.name for s in WEAPON_SPECS])
def test_weapon_length(spec: ModelSpec) -> None:
    lo, hi = _merged(spec).bounds()
    short, long = WEAPON_LENGTHS[info_for(spec.name).id]
    assert short <= hi[1] - lo[1] + 1 <= long, spec.name


def test_weapon_signature_keys() -> None:
    assert "led_amber" in _merged(_clean("rivet_pistol")).keys_used()
    assert "plasma_orange" in _merged(_clean("plasma_rifle")).keys_used()
    arc = _merged(_clean("arc_thrower")).keys_used()
    assert "led_cyan" in arc and "hazard_black" in arc
    scatter = _merged(_clean("scatter_cannon")).keys_used()
    assert "led_red" in scatter and any(k.startswith("rust_") for k in scatter)


def test_scatter_cannon_is_wide() -> None:
    lo, hi = _merged(_clean("scatter_cannon")).bounds()
    assert hi[0] - lo[0] + 1 >= 8, "a wide, double barrel"


# --- Task 11: items and ability props -------------------------------------------------

ITEM_IDS = (
    "medkit",
    "stim_injector",
    "keycard_red",
    "keycard_blue",
    "keycard_yellow",
    "scrap_pile",
    "frag_grenade",
    "deploy_turret",
    "repair_drone",
    "emp_mine",
    "toxin_dart",
    "armor_plate",
    "data_tape",
)
ITEM_SPECS = _specs_where(lambda s: s.category == "items")
# approximate (x, y, z) sizes from the plan, each allowed +-3 voxels
ITEM_SIZES = {
    "medkit": (14, 10, 8),
    "stim_injector": (3, 3, 12),
    "keycard_red": (10, 1, 7),
    "scrap_pile": (16, 16, 6),
    "frag_grenade": (8, 8, 10),
    "deploy_turret": (20, 20, 24),
    "repair_drone": (14, 14, 8),
    "emp_mine": (14, 14, 3),
    "toxin_dart": (2, 2, 10),
    "armor_plate": (18, 13, 5),
    "data_tape": (12, 8, 3),
}


def test_item_infos() -> None:
    for item_id in ITEM_IDS:
        info = ASSETS[item_id]
        assert (info.act, info.category) == ("shared", "items"), item_id
        names = sorted(s.name for s in _specs_for(item_id))
        assert names == [f"{item_id}_clean", f"{item_id}_worn"], item_id


@pytest.mark.parametrize("spec", ITEM_SPECS, ids=[s.name for s in ITEM_SPECS])
def test_items_rest_on_floor(spec: ModelSpec) -> None:
    lo, hi = _merged(spec).bounds()
    assert lo[2] == 0, spec.name
    assert abs(lo[0] + hi[0] + 1) <= 1 and abs(lo[1] + hi[1] + 1) <= 1, (spec.name, lo, hi)
    assert spec.parts[0].pivot == (0.0, 0.0, 0.0)


@pytest.mark.parametrize("item_id", sorted(ITEM_SIZES))
def test_item_sizes(item_id: str) -> None:
    lo, hi = _merged(_clean(item_id)).bounds()
    size = tuple(h - l + 1 for l, h in zip(lo, hi))
    for axis, (got, want) in enumerate(zip(size, ITEM_SIZES[item_id])):
        assert abs(got - want) <= 3, (item_id, axis, size)


def test_keycard_colours() -> None:
    colours = {"keycard_red": "led_red", "keycard_blue": "led_blue", "keycard_yellow": "led_amber"}
    for card, led in colours.items():
        keys = _merged(_clean(card)).keys_used()
        assert led in keys, card
        assert not (keys & (set(colours.values()) - {led})), card


def test_item_signature_keys() -> None:
    expect = {
        "medkit": {"medical_red"},
        "stim_injector": {"toxin_green"},
        "frag_grenade": {"led_red", "hazard_black"},
        "deploy_turret": {"led_amber"},
        "repair_drone": {"led_green"},
        "emp_mine": {"led_cyan"},
        "toxin_dart": {"toxin_green"},
        "armor_plate": {"led_cyan"},
        "data_tape": {"led_amber"},
    }
    for item_id, keys in expect.items():
        assert keys <= _merged(_clean(item_id)).keys_used(), item_id
    scrap = _merged(_clean("scrap_pile")).keys_used()
    assert any(k.startswith("rust") for k in scrap) and any(k.startswith("hull") for k in scrap)
    plate = _merged(_clean("armor_plate")).keys_used()  # shade noise renames hull/suit keys to <key>_<n>
    assert any(k.startswith("hull") for k in plate) and any(k.startswith("suit_orange") for k in plate)


# --- M2a Task 1: wall and floor colours from the reference images ---


def _rgb(hex_value: str) -> tuple[int, int, int]:
    return int(hex_value[1:3], 16), int(hex_value[3:5], 16), int(hex_value[5:7], 16)


def _ramp_luminance(base: str) -> float:
    lum = [0.2126 * r + 0.7152 * g + 0.0722 * b for r, g, b in (_rgb(PALETTE[s].hex) for s in SHADE_RAMPS[base])]
    return sum(lum) / len(lum)


def test_deck_ramp_is_darker_than_hull() -> None:
    assert _ramp_luminance("deck") < _ramp_luminance("hull")


@pytest.mark.parametrize("base", ["hull", "deck"])
def test_wall_and_floor_ramps_are_warm(base: str) -> None:
    for shade in SHADE_RAMPS[base]:
        r, g, b = _rgb(PALETTE[shade].hex)
        assert r >= g >= b, (shade, PALETTE[shade].hex)


def test_floor_plate_uses_deck() -> None:
    spec = next(s for s in RETRO_SPECS if s.name.startswith("floor_plate_clean"))
    used = _merged(spec).keys_used()
    assert any(k.startswith("deck_") for k in used), sorted(used)
    assert not any(k.startswith("hull_") and not k.startswith("hull_dark") for k in used), sorted(used)


# --- M2a Task 2: stocky body option and the station NPCs ---

NPC_IDS = ("quartermaster", "dock_worker", "station_doctor")


def _span(grid: VoxelGrid, axis: int) -> int:
    lo, hi = grid.bounds()
    return hi[axis] - lo[axis] + 1


def test_stocky_body_is_deeper_not_wider() -> None:
    from themes.retro.templates.hd_body import Outfit, build_body

    outfit = Outfit("suit_dark", "rust_dark", "rubber", "hull_dark", "dome_cyan")
    plain, stocky = build_body(outfit), build_body(outfit, stocky=True)
    for name in ("torso", "pelvis"):
        assert _span(stocky[name], 0) == _span(plain[name], 0), name
        assert _span(stocky[name], 1) == _span(plain[name], 1) + 3, name
        assert stocky[name].bounds()[0][1] == plain[name].bounds()[0][1] - 2, f"{name}: 2 deeper at the front"
    for name in set(plain) - {"torso", "pelvis"}:
        assert dict(stocky[name].items()) == dict(plain[name].items()), name


def test_npc_infos() -> None:
    for npc_id in NPC_IDS:
        info = ASSETS[npc_id]
        assert (info.act, info.category, info.rig) == ("station", "characters", "humanoid"), npc_id
        names = sorted(s.name for s in _specs_for(npc_id))
        assert names == [f"{npc_id}_clean", f"{npc_id}_worn"]


def _front_keys(grid: VoxelGrid, z_lo: int, z_hi: int) -> set[str]:
    """Keys on the front-most voxel of each (x, z) column between z_lo and z_hi."""
    front: dict[tuple[int, int], tuple[int, str]] = {}
    for (x, y, z), key in grid.items():
        if z_lo <= z <= z_hi and ((x, z) not in front or y < front[(x, z)][0]):
            front[(x, z)] = (y, key)
    return {key for _, key in front.values()}


def test_npc_signature_details() -> None:
    from themes.retro.models.characters import dock_worker, quartermaster, station_doctor
    from themes.retro.templates.hd_body import Outfit, build_body

    qm = quartermaster.build_parts()
    plain_torso = build_body(Outfit("x", "x", "x", "x", "x"))["torso"]
    assert qm["torso"].bounds()[1][1] == plain_torso.bounds()[1][1] + 1, "quartermaster is stocky (deeper back)"
    assert {"rust_dark", "hull_dark"} <= _front_keys(qm["torso"], 34, 49), "apron of pouches"
    assert "crt_green" in _front_keys(qm["head"], 56, 60), "CRT goggles"

    dw = dock_worker.build_parts()
    dw_keys = set().union(*(g.keys_used() for g in dw.values()))
    assert {"hazard_yellow", "hazard_black"} <= dw_keys, "hazard-striped coveralls"
    assert "rust_dark" in dw["pelvis"].keys_used(), "tool belt"
    assert "glass_dark" in _front_keys(dw["head"], 55, 61), "welding visor"

    doc = station_doctor.build_parts()
    assert "suit_white" in doc["leg_r"].keys_used() and "suit_white" in doc["leg_l"].keys_used(), "coat to the knees"
    assert min(z for (_, _, z), k in doc["leg_r"].items() if k == "suit_white") <= 16, "the coat is long"
    shoulder = doc["arm_r"].keys_used() | doc["arm_l"].keys_used()
    assert "medical_red" in shoulder, "red cross shoulder plate"


# --- M2a Task 3: the Grappler (hover rig) ---

GRAPPLER_ARMS = ("fl", "fr", "bl", "br")


def _grappler_parents() -> dict[str, str | None]:
    parents: dict[str, str | None] = {"body": None}
    for a in GRAPPLER_ARMS:
        for i in range(1, 5):
            parents[f"arm_{a}_{i}"] = "body" if i == 1 else f"arm_{a}_{i - 1}"
        parents[f"claw_{a}"] = f"arm_{a}_4"
        parents[f"jaw_{a}_l"] = f"claw_{a}"
        parents[f"jaw_{a}_r"] = f"claw_{a}"
    return parents


def test_grappler_info() -> None:
    info = ASSETS["grappler"]
    assert (info.act, info.category, info.rig, info.footprint_cells) == ("station", "enemies", "hover", (2, 2))
    assert [lt.marker for lt in info.lights] == ["light_eyes"]
    assert info.lights[0].color_hex == PALETTE["eye_green"].hex
    assert sorted(s.name for s in _specs_for("grappler")) == ["grappler_clean", "grappler_worn"]


def test_grappler_part_chain() -> None:
    spec = _clean("grappler")
    assert {p.name: p.parent for p in spec.parts} == _grappler_parents()
    markers = {m.name: m.parent for m in spec.markers}
    assert markers["light_eyes"] == "body"
    for a in GRAPPLER_ARMS:
        assert markers[f"claw_{a}_tip"] == f"claw_{a}"


def test_grappler_hovers() -> None:
    spec = _clean("grappler")
    parts = {p.name: p for p in spec.parts}
    assert parts["body"].grid.bounds()[0][2] >= 48, "the body floats about 0.75 cell up"
    assert _merged(spec).bounds()[0][2] >= 0


def test_grappler_has_three_eyes() -> None:
    from themes.retro.models.enemies import grappler

    body = grappler.build_parts()["body"]
    eyes = {pos for pos, key in body.items() if key == "eye_green"}
    front_y = min(y for _, y, _ in eyes)
    assert front_y == body.bounds()[0][1], "the eyes are on the front face"
    regions, seen = 0, set()
    for start in eyes:
        if start in seen:
            continue
        regions += 1
        stack = [start]
        while stack:
            x, y, z = stack.pop()
            if (x, y, z) in seen or (x, y, z) not in eyes:
                continue
            seen.add((x, y, z))
            stack += [(x + dx, y + dy, z + dz) for dx, dy, dz in
                      ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
    assert regions == 3


def test_grappler_inside_footprint() -> None:
    lo, hi = _merged(_clean("grappler")).bounds()
    assert lo[0] >= -64 and hi[0] <= 63 and lo[1] >= -64 and hi[1] <= 63


# --- M2a Task 5: the eight priority-2 station props ---

NEW_PROPS = ("robot_arm", "cargo_crane", "vending_machine", "bunk", "locker", "med_station", "cryo_pod", "hazard_barrier")
# prop -> (mount, light marker or None, light colour key); every one is one cell, since the level builder
# places one prop per cell
NEW_PROP_PLAN: dict[str, tuple[str, str | None, str | None]] = {
    "robot_arm": ("floor", None, None),
    "cargo_crane": ("floor", None, None),
    "vending_machine": ("floor", "light_front", "led_amber"),
    "bunk": ("floor", None, None),
    "locker": ("wall", None, None),
    "med_station": ("wall", "light_screen", "led_green"),
    "cryo_pod": ("floor", "light_glass", "led_cyan"),
    "hazard_barrier": ("floor", None, None),
}


@pytest.mark.parametrize("spec", PROP_SPECS, ids=[s.name for s in PROP_SPECS])
def test_props_inside_footprint(spec: ModelSpec) -> None:
    info = info_for(spec.name)
    if info.connects:
        return  # connected props (pipes, cable tray) reach the cell edges by design
    cells_x, cells_y = info.footprint_cells or (1, 1)
    lo, hi = _merged(spec).bounds()
    assert lo[0] >= -32 * cells_x and hi[0] <= 32 * cells_x - 1, (spec.name, lo, hi)
    assert lo[1] >= -32 * cells_y and hi[1] <= 32 * cells_y - 1, (spec.name, lo, hi)


def test_new_prop_infos() -> None:
    for prop_id, (mount, marker, colour) in NEW_PROP_PLAN.items():
        info = ASSETS[prop_id]
        assert (info.act, info.category, info.footprint_cells, info.mount) == ("station", "props", (1, 1), mount), prop_id
        names = sorted(s.name for s in _specs_for(prop_id))
        if marker is None:
            assert info.lights == (), prop_id
            assert names == [f"{prop_id}_clean", f"{prop_id}_worn"], prop_id
        else:
            assert [(lt.marker, lt.color_hex) for lt in info.lights] == [(marker, PALETTE[colour].hex)], prop_id
            assert names == sorted(f"{prop_id}_{w}_{p}" for w in ("clean", "worn") for p in ("on", "off")), prop_id
            assert colour in _merged(_clean(prop_id)).keys_used(), prop_id


@pytest.mark.parametrize("prop_id", NEW_PROPS)
def test_tall_props_under_wall_height(prop_id: str) -> None:
    for spec in _specs_for(prop_id):
        assert _merged(spec).bounds()[1][2] < 96, spec.name


def test_hazard_barrier_is_striped() -> None:
    keys = _merged(_clean("hazard_barrier")).keys_used()
    assert "hazard_black" in keys and any(k.startswith("hazard_yellow") for k in keys)


# --- Space-Corp office furniture, shelves, workstations & readout sensors ---

OFFICE_PROP_PLAN: dict[str, tuple[tuple[int, int], str, str | None, str | None, str | None]] = {
    "workstation_desk": ((2, 1), "floor", None, "light_screen", "crt_green"),
    "workstation_engineering": ((2, 1), "floor", None, "light_screen", "led_amber"),
    "workstation_compact": ((1, 1), "wall", None, "light_screen", "crt_green"),
    "shelf_utility": ((1, 1), "wall", None, None, None),
    "shelf_office_wall": ((2, 1), "wall", None, None, None),
    "shelf_archive": ((1, 1), "floor", None, "light_header", "led_cyan"),
    "sensor_radar_console": ((1, 1), "floor", "readout", "light_scope", "crt_green"),
    "sensor_spectrum_rack": ((1, 1), "wall", "readout", "light_bars", "led_cyan"),
    "sensor_holo_pedestal": ((1, 1), "floor", "readout", "light_holo", "dome_cyan"),
    "office_sofa_curved": ((2, 1), "floor", None, None, None),
    "office_chair_pod": ((1, 1), "floor", None, None, None),
    "office_chair_swivel": ((1, 1), "floor", None, None, None),
    "office_chair_task": ((1, 1), "floor", None, None, None),
    "office_table_coffee": ((1, 1), "floor", None, None, None),
    "office_table_conference": ((2, 1), "floor", None, None, None),
    "office_credenza": ((2, 1), "wall", None, None, None),
    "office_lamp_floor": ((1, 1), "floor", None, "light_lamp", "dome_amber"),
    "office_planter_pod": ((1, 1), "floor", None, None, None),
    "office_divider_screen": ((2, 1), "floor", None, None, None),
}
READOUT_PREFIXES = ("rotor_", "sweep_", "bar_", "needle_", "pulse_")
CORP_FURNITURE_IDS = tuple(k for k in OFFICE_PROP_PLAN if k.startswith("office_"))


def test_office_prop_infos() -> None:
    for prop_id, (footprint, mount, rig, marker, colour) in OFFICE_PROP_PLAN.items():
        info = ASSETS[prop_id]
        assert (info.act, info.category, info.footprint_cells, info.mount, info.rig) == (
            "station", "props", footprint, mount, rig,
        ), prop_id
        names = sorted(s.name for s in _specs_for(prop_id))
        if marker is None:
            assert info.lights == (), prop_id
            assert names == [f"{prop_id}_clean", f"{prop_id}_worn"], prop_id
        else:
            assert [(lt.marker, lt.color_hex) for lt in info.lights] == [(marker, PALETTE[colour].hex)], prop_id
            assert names == sorted(f"{prop_id}_{w}_{p}" for w in ("clean", "worn") for p in ("on", "off")), prop_id
            assert colour in _merged(_clean(prop_id)).keys_used(), prop_id


@pytest.mark.parametrize("prop_id", sorted(OFFICE_PROP_PLAN))
def test_office_props_under_wall_height(prop_id: str) -> None:
    for spec in _specs_for(prop_id):
        assert _merged(spec).bounds()[1][2] < 96, spec.name


@pytest.mark.parametrize("sensor_id", ("sensor_radar_console", "sensor_spectrum_rack", "sensor_holo_pedestal"))
def test_readout_terminals_have_animated_subparts(sensor_id: str) -> None:
    for spec in _specs_for(sensor_id):
        parts = {p.name: p for p in spec.parts}
        assert "body" in parts and parts["body"].parent is None, spec.name
        animated = [p for p in spec.parts if p.name.startswith(READOUT_PREFIXES)]
        assert len(animated) >= 2, spec.name
        for part in animated:
            assert part.parent == "body", (spec.name, part.name)
            assert len(part.grid) > 0, (spec.name, part.name)


@pytest.mark.parametrize("furniture_id", CORP_FURNITURE_IDS)
def test_space_corp_furniture_uses_shared_palette(furniture_id: str) -> None:
    used = _merged(_clean(furniture_id)).keys_used()
    families = {k.split("_")[0] + "_" + k.split("_")[1] for k in used if k.startswith(("corp_", "foliage_"))}
    assert len(families) >= 2, (furniture_id, sorted(used))
