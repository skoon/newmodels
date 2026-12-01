"""Tests for the Voxel Retro-Futuristic theme packet and its models."""

import re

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
    "mini_drone",
    "robot_vacuum",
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
    # M3a: derelict act
    "derelict_wall_straight",
    "wall_breached",
    "floor_grate_holed",
    "overgrown_console",
    "brood_mother",
    "rust_walker",
    "cube_sentinel",
    "spark_mites",
    "brood_small",
    "brood_medium",
    "derelict_floor_plate",
    "derelict_floor_grate",
    "derelict_wall_post",
    "derelict_wall_end",
    "derelict_wall_corner",
    "derelict_wall_t",
    "derelict_wall_cross",
    "derelict_door_blast",
    "derelict_door_airlock",
    "derelict_stairs",
    "derelict_pillar",
    "wall_cables_torn",
    "wall_sparking",
    "broken_terminal",
    "sparking_cable_wall",
    "collapsed_bulkhead",
    "torn_grate",
    "debris_pile",
    "bot_carcass",
    "junction_box_sparking",
    "growth_floor",
    "growth_mass",
    "cockpit_console",
    "survivor_worker",
    "survivor_scientist",
    "survivor_pilot",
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
    lambda s: s.category == "tiles" and info_for(s.name).id.removeprefix("derelict_").startswith("floor_")
)
WALL_SPECS = _specs_where(
    lambda s: s.category == "tiles" and info_for(s.name).id.removeprefix("derelict_").startswith("wall_")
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

DERELICT_ENEMY_IDS = ("cube_sentinel", "spark_mites", "brood_small", "brood_medium")
ENEMY_IDS = (
    "spider_drone",
    "security_bot",
    "wall_turret",
    "mini_drone",
    "robot_vacuum",
    "rust_walker",
    "cube_sentinel",
    "spark_mites",
    "brood_small",
    "brood_medium",
)


def test_enemy_infos() -> None:
    rigs = {
        "spider_drone": "multileg",
        "security_bot": "humanoid",
        "wall_turret": "turret",
        "mini_drone": "drone",
        "robot_vacuum": "wheeled",
        "cube_sentinel": "drone",
        "spark_mites": "swarm",
        "brood_small": "alien",
        "brood_medium": "alien",
    }
    for enemy_id, rig in rigs.items():
        info = ASSETS[enemy_id]
        act = "derelict" if enemy_id in DERELICT_ENEMY_IDS else "station"
        assert (info.act, info.category, info.rig) == (act, "enemies", rig)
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


# --- M2d Task 2: the small enemies ---

SMALL_ENEMY_PARTS = {
    "mini_drone": ("drone", {"body", "eye", "thruster_l", "thruster_r"}),
    "robot_vacuum": ("wheeled", {"body", "brush", "bumper", "light"}),
}


def _bounds_volume(spec: ModelSpec) -> int:
    lo, hi = _merged(spec).bounds()
    return (hi[0] - lo[0] + 1) * (hi[1] - lo[1] + 1) * (hi[2] - lo[2] + 1)


def test_small_enemy_info() -> None:
    for enemy_id, (rig, _) in SMALL_ENEMY_PARTS.items():
        info = ASSETS[enemy_id]
        assert (info.act, info.category, info.rig, info.footprint_cells) == ("station", "enemies", rig, (1, 1))


def test_small_enemy_parts() -> None:
    for enemy_id, (_, parts) in SMALL_ENEMY_PARTS.items():
        for spec in _specs_for(enemy_id):
            assert {p.name for p in spec.parts} == parts, spec.name
            assert {p.name: p.parent for p in spec.parts}["body"] is None


def test_mini_drone_has_muzzle() -> None:
    spec = _clean("mini_drone")
    markers = {m.name: m for m in spec.markers}
    assert markers["muzzle"].parent == "body"
    body_lo, _ = {p.name: p for p in spec.parts}["body"].grid.bounds()
    assert markers["muzzle"].position[2] <= body_lo[2] + 2, "the emitter is underneath"


def test_mini_drone_smaller_than_spider() -> None:
    assert _bounds_volume(_clean("mini_drone")) <= 0.6 * _bounds_volume(_clean("spider_drone"))
    assert _merged(_clean("mini_drone")).bounds()[0][2] == 0, "modelled with its underside at z = 0"


def test_robot_vacuum_is_low() -> None:
    lo, hi = _merged(_clean("robot_vacuum")).bounds()
    assert lo[2] == 0 and hi[2] <= 21


# --- M3a Task 1: derelict palette, re-colour, wear and the first look targets -----------

DERELICT_TILE_IDS = [
    "derelict_wall_straight",
    "derelict_floor_plate",
    "derelict_floor_grate",
    "derelict_wall_post",
    "derelict_wall_end",
    "derelict_wall_corner",
    "derelict_wall_t",
    "derelict_wall_cross",
    "derelict_door_blast",
    "derelict_door_airlock",
    "derelict_stairs",
    "derelict_pillar",
]
DERELICT_IDS = [
    *DERELICT_TILE_IDS,
    "wall_breached",
    "wall_cables_torn",
    "wall_sparking",
    "floor_grate_holed",
    "overgrown_console",
    "rust_walker",
    "survivor_worker",
    "survivor_scientist",
    "survivor_pilot",
    *DERELICT_ENEMY_IDS,
]


def _lum(key: str) -> float:
    r, g, b = _rgb(PALETTE[key].hex)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _mean_lum(base: str) -> float:
    shades = SHADE_RAMPS[base]
    return sum(_lum(s) for s in shades) / len(shades)


def test_derelict_ramps_rules() -> None:
    assert _mean_lum("dhull") < _mean_lum("hull")
    assert _mean_lum("ddeck") < _mean_lum("deck")
    for base in ("dhull", "ddeck"):
        for shade in SHADE_RAMPS[base]:
            r, g, b = _rgb(PALETTE[shade].hex)
            assert r > g > b and r - b >= 24, f"{shade} should read as warm rusted brown (derelict_ship.jpg)"
    for base in ("growth", "alien_green"):
        for shade in SHADE_RAMPS[base]:
            r, g, b = _rgb(PALETTE[shade].hex)
            assert g > r and g > b, shade
    for shade in SHADE_RAMPS["alien_bone"]:
        r, g, b = _rgb(PALETTE[shade].hex)
        assert r >= g >= b, shade
    assert len(SHADE_RAMPS["hazard_faded"]) == 2
    assert "alien_dark" in PALETTE and "alien_dark" not in SHADE_RAMPS
    for key in ("sac_yellow", "eye_white", "spark_white", "mite_glow"):
        assert PALETTE[key].emission > 0, key
        assert PALETTE[key].off_key == f"{key}_off", key
        assert PALETTE[f"{key}_off"].emission == 0, key


def test_recolour_keeps_every_position() -> None:
    from themes.retro.derelict import DERELICT_RECOLOUR, recolour

    grid = VoxelGrid()
    grid.set((0, 0, 0), "hull")
    grid.set((1, 0, 0), "deck")
    grid.set((2, 0, 0), "hazard_yellow")
    grid.set((3, 0, 0), "rust")
    grid.set((4, 0, 0), "grate")
    out = recolour(grid, DERELICT_RECOLOUR)
    assert out is not grid
    assert dict(out.items()) == {
        (0, 0, 0): "dhull",
        (1, 0, 0): "ddeck",
        (2, 0, 0): "hazard_faded",
        (3, 0, 0): "rust",
        (4, 0, 0): "rust_dark",
    }
    assert grid.get((0, 0, 0)) == "hull", "the input grid is left untouched"


def test_recolour_unknown_keys_kept() -> None:
    from themes.retro.derelict import recolour

    grid = VoxelGrid()
    grid.set((0, 0, 0), "steel")
    assert dict(recolour(grid, {"hull": "dhull"}).items()) == {(0, 0, 0): "steel"}
    assert dict(recolour(grid, {}).items()) == {(0, 0, 0): "steel"}


def test_derelict_wear_heavier_than_retro() -> None:
    from themes.retro.derelict import derelict_wear_rules
    from themes.retro.wear import retro_wear_rules

    rules, base = derelict_wear_rules(), retro_wear_rules()
    assert (rules.stain_count, rules.chip_chance, rules.dead_chance) == (56, 0.035, 0.3)
    assert rules.stain_count > base.stain_count
    assert rules.chip_chance > base.chip_chance
    assert rules.dead_chance > base.dead_chance
    assert {"dhull", "ddeck", "grate", "crate_wood", "growth"} <= set(rules.stain_map)
    for stains in rules.stain_map.values():
        assert set(stains) <= set(PALETTE)


def test_derelict_variants_use_derelict_rules_unless_given() -> None:
    from themes.retro.derelict import derelict_variants
    from themes.retro.wear import retro_wear_rules
    from voxelkit.manifest import AssetInfo

    info = AssetInfo("probe", "derelict", "props")
    grid = VoxelGrid()
    grid.fill_box((0, 0, 0), (15, 15, 15), "hull")
    heavy = derelict_variants(info, grid, power_variants=False)
    light = derelict_variants(info, grid, power_variants=False, rules=retro_wear_rules())
    assert [s.name for s in heavy] == ["probe_clean", "probe_worn"]
    assert dict(heavy[1].parts[0].grid.items()) != dict(light[1].parts[0].grid.items())


def test_derelict_assets_are_derelict() -> None:
    for base_id in DERELICT_IDS:
        assert ASSETS[base_id].act == "derelict", base_id
        assert _specs_for(base_id), base_id


def test_derelict_wall_straight_is_recoloured_wall_straight() -> None:
    from themes.retro.models.tiles import derelict_wall_straight, wall_straight

    clean = derelict_wall_straight.build_clean()
    ref = wall_straight.build_clean()
    assert {p for p, _ in clean.items()} == {p for p, _ in ref.items()}
    used = clean.keys_used()
    assert "dhull" in used and not used & {"hull", "deck", "hazard_yellow"}
    assert ASSETS["derelict_wall_straight"].connects == ("+X", "-X")


def test_wall_breached_has_see_through_hole() -> None:
    grid = _merged(_clean("wall_breached"))
    assert ASSETS["wall_breached"].connects == ("+X", "-X")
    open_columns = [
        (x, z)
        for x in range(-14, 15)
        for z in range(24, 73)
        if all((x, y, z) not in grid for y in range(-CORE, CORE))
    ]
    assert len(open_columns) >= 300
    # ragged, not a clean rectangle
    assert len(open_columns) < 29 * 49
    assert {x for x, _ in open_columns} >= set(range(-8, 9))
    for side in ("+X", "-X"):
        missing = [
            (a, z)
            for a in range(-CORE + 1, CORE - 1)
            for z in range(0, 96)
            if _edge_column(side, a, z) not in grid
        ]
        assert not missing, (side, missing[:5])


def _clusters(points: set[tuple[int, int]], reach: int) -> int:
    remaining, count = set(points), 0
    while remaining:
        count += 1
        stack = [remaining.pop()]
        while stack:
            x, y = stack.pop()
            near = {p for p in remaining if abs(p[0] - x) <= reach and abs(p[1] - y) <= reach}
            remaining -= near
            stack.extend(near)
    return count


def test_floor_grate_holed_has_holes_to_subfloor() -> None:
    grid = _merged(_clean("floor_grate_holed"))
    plain = _merged(_clean("floor_grate"))
    inner = [(x, y) for x in range(-27, 27) for y in range(-27, 27)]
    opened = {
        (x, y)
        for x, y in inner
        if (x, y, -1) in plain and all((x, y, z) not in grid for z in (-1, -2, -3))
    }
    assert len(opened) >= 40
    assert all(grid.get((x, y, -4)) == "subfloor" for x, y in opened)
    assert 2 <= _clusters(opened, 4) <= 3
    assert _merged(_clean("floor_grate_holed")).bounds()[1][2] == -1


def test_overgrown_console_growth_cover() -> None:
    grid = _merged(_clean("overgrown_console"))
    tops: dict[tuple[int, int], tuple[int, str]] = {}
    for (x, y, z), key in grid.items():
        if (x, y) not in tops or z > tops[(x, y)][0]:
            tops[(x, y)] = (z, key)
    body = [key for z, key in tops.values() if z > 3]
    growth = [key for key in body if key.startswith("growth")]
    assert len(growth) / len(body) >= 0.3
    assert any(z <= 1 and key.startswith("growth") for (_, _, z), key in grid.items()), "spills onto the floor"


def test_overgrown_console_lights_and_power() -> None:
    info = ASSETS["overgrown_console"]
    assert [lt.marker for lt in info.lights] == ["light_screen"]
    names = sorted(s.name for s in _specs_for("overgrown_console"))
    assert names == sorted(f"overgrown_console_{w}_{p}" for w in ("clean", "worn") for p in ("on", "off"))


# --- M3a Task 2: the alien template and the Brood Mother ---

ALIEN_HEIGHTS = (28, 64, 112)
ALIEN_PARENTS: dict[str, str | None] = {
    "pelvis": None,
    "torso": "pelvis",
    "head": "torso",
    "sac": "head",
    "arm_r": "torso",
    "arm_l": "torso",
    "forearm_r": "arm_r",
    "forearm_l": "arm_l",
    "scythe_r": "torso",
    "scythe_l": "torso",
    "leg_r": "pelvis",
    "leg_l": "pelvis",
    "shin_r": "leg_r",
    "shin_l": "leg_l",
    "foot_r": "shin_r",
    "foot_l": "shin_l",
}
_NEIGHBOURS = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))


def _alien(height: int) -> dict[str, VoxelGrid]:
    from themes.retro.templates.alien_body import build_alien

    return build_alien(height, scythe_length=round(height * 0.2))


def _blobs(voxels: set[tuple[int, int, int]]) -> int:
    seen: set[tuple[int, int, int]] = set()
    count = 0
    for start in voxels:
        if start in seen:
            continue
        count += 1
        stack = [start]
        while stack:
            x, y, z = stack.pop()
            if (x, y, z) in seen or (x, y, z) not in voxels:
                continue
            seen.add((x, y, z))
            stack += [(x + dx, y + dy, z + dz) for dx, dy, dz in _NEIGHBOURS]
    return count


def test_alien_rig_parts() -> None:
    from themes.retro.templates.alien_body import ALIEN_PARTS, alien_skeleton
    from voxelkit.manifest import RIGS

    assert "alien" in RIGS
    assert set(ALIEN_PARTS) == set(ALIEN_PARENTS) and len(ALIEN_PARTS) == len(ALIEN_PARENTS)
    for height in ALIEN_HEIGHTS:
        skeleton = alien_skeleton(height)
        assert {name: parent for name, (_, parent) in skeleton.items()} == ALIEN_PARENTS
        assert set(_alien(height)) == set(ALIEN_PARTS)


@pytest.mark.parametrize("height", ALIEN_HEIGHTS)
def test_alien_heights(height: int) -> None:
    grid = merge_grids(list(_alien(height).values()))
    lo, hi = grid.bounds()
    assert lo[2] == 0
    assert abs(hi[2] - lo[2] + 1 - height) <= 2


@pytest.mark.parametrize("height", ALIEN_HEIGHTS)
def test_alien_parts_are_solid_and_disjoint(height: int) -> None:
    parts = _alien(height)
    assert all(len(grid) > 0 for grid in parts.values()), [n for n, g in parts.items() if not len(g)]
    assert len(merge_grids(list(parts.values()))) == sum(len(g) for g in parts.values())


@pytest.mark.parametrize("height", (0, 27, 63, 100, 113, 128))
def test_alien_rejects_other_heights(height: int) -> None:
    from themes.retro.templates.alien_body import alien_skeleton, build_alien

    with pytest.raises(ValueError, match="height"):
        alien_skeleton(height)
    with pytest.raises(ValueError, match="height"):
        build_alien(height, scythe_length=10)


def test_alien_rejects_non_positive_scythe() -> None:
    from themes.retro.templates.alien_body import build_alien

    with pytest.raises(ValueError, match="scythe"):
        build_alien(64, scythe_length=0)


@pytest.mark.parametrize("height", ALIEN_HEIGHTS)
def test_alien_legs_bend_backward(height: int) -> None:
    """+Y is back: the ankle sits behind the knee, so the legs bend the wrong way for a human."""
    from themes.retro.templates.alien_body import alien_skeleton

    skeleton = alien_skeleton(height)
    for side in ("r", "l"):
        assert skeleton[f"foot_{side}"][0][1] > skeleton[f"shin_{side}"][0][1]


@pytest.mark.parametrize("height", ALIEN_HEIGHTS)
def test_alien_mirrors(height: int) -> None:
    from themes.retro.templates.alien_body import alien_skeleton

    skeleton, parts = alien_skeleton(height), _alien(height)
    for name in parts:
        if not name.endswith("_r"):
            continue
        (x, y, z), _ = skeleton[name]
        assert skeleton[name[:-2] + "_l"][0] == (-x, y, z), name
        right = {(-1 - px, py, pz): key for (px, py, pz), key in parts[name].items()}
        assert right == dict(parts[name[:-2] + "_l"].items()), name


@pytest.mark.parametrize("height", ALIEN_HEIGHTS)
def test_alien_centre_parts_are_symmetric(height: int) -> None:
    parts = _alien(height)
    for name in ("pelvis", "torso", "head", "sac"):
        voxels = dict(parts[name].items())
        assert {(-1 - x, y, z): key for (x, y, z), key in voxels.items()} == voxels, name


@pytest.mark.parametrize("height", ALIEN_HEIGHTS)
def test_alien_signature_keys(height: int) -> None:
    parts = _alien(height)
    assert "sac_yellow" in parts["sac"].keys_used()
    assert "eye_white" in parts["head"].keys_used()
    assert {"alien_bone", "alien_green", "growth"} <= parts["torso"].keys_used()
    assert "alien_bone" in parts["pelvis"].keys_used()
    assert "alien_bone" in parts["shin_r"].keys_used()
    assert "alien_bone" in parts["scythe_r"].keys_used()
    assert "alien_bone" in parts["foot_r"].keys_used(), "claws"


def test_alien_has_four_cheek_sacs() -> None:
    voxels = {pos for pos, _ in _alien(112)["sac"].items()}
    assert _blobs({p for p in voxels if p[0] < 0}) == 1, "the two sacs on one cheek cluster together"
    assert _blobs({p for p in voxels if p[0] >= 0}) == 1
    assert sum(1 for x, _, _ in voxels if x < 0) == sum(1 for x, _, _ in voxels if x >= 0)
    # four sacs: each cheek has an upper-front and a lower-back lobe at different heights
    for side in (lambda x: x < 0, lambda x: x >= 0):
        zs = sorted({z for x, _, z in voxels if side(x)})
        assert zs[-1] - zs[0] >= 6


def test_alien_scythe_length_scales_the_blade() -> None:
    from themes.retro.templates.alien_body import build_alien

    short = build_alien(112, scythe_length=14)["scythe_r"].bounds()
    long = build_alien(112, scythe_length=28)["scythe_r"].bounds()
    assert (long[1][2] - long[0][2]) > (short[1][2] - short[0][2]) + 8


def test_alien_head_faces_front() -> None:
    from themes.retro.templates.alien_body import alien_skeleton

    head = _alien(112)["head"]
    eyes = [pos for pos, key in head.items() if key == "eye_white"]
    lo, hi = head.bounds()
    pivot_y = alien_skeleton(112)["head"][0][1]
    assert max(y for _, y, _ in eyes) < pivot_y, "the eyes are in front of the neck"
    assert hi[1] - pivot_y > pivot_y - lo[1], "the crest sweeps back past the face"


def test_brood_mother_info() -> None:
    info = ASSETS["brood_mother"]
    assert (info.act, info.category, info.rig, info.footprint_cells) == ("derelict", "enemies", "alien", (2, 2))
    assert [(lt.marker, lt.color_hex, lt.intensity, lt.range_m) for lt in info.lights] == [
        ("light_sacs", PALETTE["sac_yellow"].hex, 1.5, 2.5)
    ]
    assert sorted(s.name for s in _specs_for("brood_mother")) == ["brood_mother_clean", "brood_mother_worn"]


def test_brood_mother_signature() -> None:
    from themes.retro.templates.alien_body import ALIEN_PARTS

    for spec in _specs_for("brood_mother"):
        parts = {p.name: p for p in spec.parts}
        assert set(parts) == set(ALIEN_PARTS)
        assert {name: p.parent for name, p in parts.items()} == ALIEN_PARENTS
        assert "sac_yellow" in parts["sac"].grid.keys_used()
        assert "eye_white" in parts["head"].grid.keys_used()
        assert any(k.startswith("alien_bone") for k in parts["torso"].grid.keys_used())
        markers = {m.name: m.parent for m in spec.markers}
        assert markers["muzzle"] == "head"
        assert markers["light_sacs"] == "sac"
        lo, hi = _merged(spec).bounds()
        assert lo[2] == 0 and abs(hi[2] + 1 - 112) <= 2
        assert lo[0] >= -64 and hi[0] <= 63 and lo[1] >= -64 and hi[1] <= 63, "inside the 2x2 footprint"


def test_brood_mother_muzzle_is_at_the_front_of_the_mouth() -> None:
    spec = _clean("brood_mother")
    muzzle = next(m for m in spec.markers if m.name == "muzzle")
    head = {p.name: p for p in spec.parts}["head"].grid
    assert muzzle.position[1] <= head.bounds()[0][1] + 1
    assert abs(muzzle.position[0]) < 1


def test_brood_mother_sacs_and_eyes_never_burn_out() -> None:
    for spec in _specs_for("brood_mother"):
        assert not any(k.endswith("_off") for k in _merged(spec).keys_used()), spec.name


# --- M3a Task 3: the rust walker ---------------------------------------------------------

RUST_KEYS = {"rust", "rust_dark"}


def test_rust_walker_info() -> None:
    info = ASSETS["rust_walker"]
    assert (info.act, info.category, info.rig, info.footprint_cells) == ("derelict", "enemies", "humanoid", (1, 1))
    assert sorted(s.name for s in _specs_for("rust_walker")) == ["rust_walker_clean", "rust_walker_worn"]


def test_rust_walker_height() -> None:
    from voxelkit.manifest import HUMANOID_PARTS

    for spec in _specs_for("rust_walker"):
        assert {p.name for p in spec.parts} == set(HUMANOID_PARTS)
        lo, hi = _merged(spec).bounds()
        assert lo[2] == 0 and 78 <= hi[2] + 1 <= 82, spec.name
        assert lo[0] >= -HALF and hi[0] < HALF and lo[1] >= -HALF and hi[1] < HALF, "inside its 1x1 cell"


def test_rust_walker_is_mostly_rust() -> None:
    for spec in _specs_for("rust_walker"):
        bases = [re.sub(r"_\d+$", "", key) for _, key in _merged(spec).items()]
        assert sum(1 for b in bases if b in RUST_KEYS) / len(bases) > 0.5, spec.name
        assert "dhull" in bases, "armour plates"


def test_rust_walker_eyes_yellow() -> None:
    for spec in _specs_for("rust_walker"):
        head = {p.name: p for p in spec.parts}["head"].grid
        eyes = [pos for pos, key in head.items() if key.startswith("eye_yellow")]
        assert eyes and all(y < 0 for _, y, _ in eyes), "yellow eyes on the front face"


def test_rust_walker_has_heavy_forearms() -> None:
    parts = {p.name: p for p in _clean("rust_walker").parts}
    assert len(parts["forearm_r"].grid) > len(parts["arm_r"].grid)
    assert parts["forearm_r"].parent == "arm_r" and parts["arm_r"].parent == "torso"


# --- M3a Task 5: the rest of the derelict tile set ----------------------------------------


def _parts_positions(spec: ModelSpec) -> dict[str, set[tuple[int, int, int]]]:
    return {part.name: {p for p, _ in part.grid.items()} for part in spec.parts}


@pytest.mark.parametrize("base_id", DERELICT_TILE_IDS)
def test_derelict_tiles_match_station_shapes(base_id: str) -> None:
    station_id = base_id.removeprefix("derelict_")
    derelict, station = _specs_for(base_id), {s.name: s for s in _specs_for(station_id)}
    assert derelict, base_id
    assert ASSETS[base_id].connects == ASSETS[station_id].connects
    assert ASSETS[base_id].rig == ASSETS[station_id].rig
    for spec in derelict:
        if "_worn" in spec.name:
            continue  # wear chips voxels; the clean pieces carry the shape
        ref = station[spec.name.replace(base_id, station_id, 1)]
        got, want = _parts_positions(spec), _parts_positions(ref)
        if len(ref.parts) > 1:  # single parts are named after their variant
            assert [p.name for p in spec.parts] == [p.name for p in ref.parts], spec.name
        assert [p.pivot for p in spec.parts] == [p.pivot for p in ref.parts], spec.name
        assert {m.name for m in spec.markers} == {m.name for m in ref.markers}, spec.name
        assert list(got.values()) == list(want.values()), spec.name
        used = _merged(spec).keys_used()
        assert not used & {"hull", "deck", "grate", "hazard_yellow"}, (spec.name, used)


def test_wall_sparking_light() -> None:
    info = ASSETS["wall_sparking"]
    assert [(lt.marker, lt.color_hex) for lt in info.lights] == [("light_spark", PALETTE["spark_white"].hex)]
    assert (info.lights[0].intensity, info.lights[0].range_m) == (1.2, 2.0)
    names = {s.name for s in _specs_for("wall_sparking")}
    assert {"wall_sparking_clean_on", "wall_sparking_clean_off", "wall_sparking_worn_on", "wall_sparking_worn_off"} <= names
    spec = next(s for s in _specs_for("wall_sparking") if s.name == "wall_sparking_clean_on")
    assert "light_spark" in {m.name for m in spec.markers}
    sparks = [p for p, k in _merged(spec).items() if k == "spark_white"]
    assert len(sparks) >= 30
    assert max(z for _, _, z in sparks) - min(z for _, _, z in sparks) >= 30
    off = next(s for s in _specs_for("wall_sparking") if s.name == "wall_sparking_clean_off")
    assert "spark_white" not in _merged(off).keys_used()


def test_wall_cables_torn_hangs_within_proud_limit() -> None:
    torn = _merged(_clean("wall_cables_torn"))
    intact = _merged(_clean("wall_straight_cables"))
    lo, _ = torn.bounds()
    assert -CORE - lo[1] <= PROUD_MAX
    cables = {"cable_black", "cable_red", "cable_yellow"}
    assert cables <= torn.keys_used()
    for key in cables:
        torn_xs = {x for (x, _, _), k in torn.items() if k == key}
        intact_xs = {x for (x, _, _), k in intact.items() if k == key}
        assert intact_xs - torn_xs, f"{key} run was not cut"
        # a loose end hangs below the lowest point of the intact run
        low_intact = min(z for (_, _, z), k in intact.items() if k == key)
        assert min(z for (_, _, z), k in torn.items() if k == key) < low_intact, key


# --- M3a Task 6: derelict props, growth and the cockpit console ---------------------------

DERELICT_PROP_PLAN: dict[str, tuple[tuple[int, int], str]] = {
    "broken_terminal": ((1, 1), "floor"),
    "sparking_cable_wall": ((1, 1), "wall"),
    "collapsed_bulkhead": ((2, 1), "floor"),
    "torn_grate": ((1, 1), "floor"),
    "debris_pile": ((1, 1), "floor"),
    "bot_carcass": ((1, 1), "floor"),
    "junction_box_sparking": ((1, 1), "wall"),
    "growth_floor": ((1, 1), "floor"),
    "growth_mass": ((1, 1), "floor"),
    "cockpit_console": ((2, 1), "floor"),
}


def _top(base_id: str) -> int:
    return _merged(_clean(base_id)).bounds()[1][2]


def test_derelict_prop_infos() -> None:
    for prop_id, (footprint, mount) in DERELICT_PROP_PLAN.items():
        info = ASSETS[prop_id]
        assert (info.act, info.category, info.footprint_cells, info.mount) == ("derelict", "props", footprint, mount), prop_id
    assert ASSETS["cockpit_console"].lights[0].marker == "light_screen"


def test_derelict_prop_power_variants() -> None:
    powered = {"sparking_cable_wall", "junction_box_sparking", "cockpit_console"}
    for prop_id in DERELICT_PROP_PLAN:
        names = {s.name for s in _specs_for(prop_id)}
        assert (f"{prop_id}_clean_on" in names) == (prop_id in powered), prop_id
        assert f"{prop_id}_worn" in names or f"{prop_id}_worn_on" in names, prop_id


def test_derelict_prop_heights() -> None:
    assert 40 <= _top("collapsed_bulkhead") + 1 <= 90
    assert _top("torn_grate") + 1 >= 24
    assert 16 <= _top("debris_pile") + 1 <= 40
    assert _top("bot_carcass") + 1 <= 24


def test_growth_floor_is_walk_over() -> None:
    grid = _merged(_clean("growth_floor"))
    assert {k.rsplit("_", 1)[0] for k in grid.keys_used()} == {"growth"}  # shading adds _N suffixes
    assert _top("growth_floor") < 11
    assert len(grid) >= 300


def test_growth_mass_height() -> None:
    grid = _merged(_clean("growth_mass"))
    assert 90 <= _top("growth_mass") + 1 <= 96
    tops: dict[tuple[int, int], int] = {}
    for (x, y, z), _ in grid.items():
        tops[(x, y)] = max(tops.get((x, y), -1), z)
    tall = sum(1 for t in tops.values() if t >= 80)
    assert tall >= 0.25 * len(tops), f"only {tall} of {len(tops)} columns reach z >= 80; a spike is not a mass"
    assert {"growth", "dhull"} <= {k.rsplit("_", 1)[0] for k in grid.keys_used()}


@pytest.mark.parametrize("base_id", ["sparking_cable_wall", "junction_box_sparking"])
def test_sparking_props_have_spark_light(base_id: str) -> None:
    info = ASSETS[base_id]
    assert [(lt.marker, lt.color_hex, lt.intensity, lt.range_m) for lt in info.lights] == [
        ("light_spark", PALETTE["spark_white"].hex, 1.2, 2.0)
    ]
    on = next(s for s in _specs_for(base_id) if s.name == f"{base_id}_clean_on")
    assert "light_spark" in {m.name for m in on.markers}
    assert "spark_white" in _merged(on).keys_used()
    off = next(s for s in _specs_for(base_id) if s.name == f"{base_id}_clean_off")
    assert "spark_white" not in _merged(off).keys_used()


def test_bot_carcass_eyes_dead() -> None:
    used = _merged(_clean("bot_carcass")).keys_used()
    assert "eye_yellow_off" in used
    assert "eye_yellow" not in used and "eye_red" not in used


def test_cockpit_console_has_screens() -> None:
    grid = _merged(_clean("cockpit_console"))
    assert "crt_green" in grid.keys_used()
    assert {"led_red", "led_green"} & grid.keys_used()
    lo, hi = grid.bounds()
    assert hi[0] - lo[0] + 1 >= 90, "spans two cells"
    greens = [x for (x, _, _), k in grid.items() if k == "crt_green"]
    assert min(greens) < -8 and max(greens) > 8, "twin screens either side of centre"


def test_broken_terminal_screen_dark_with_crack() -> None:
    from themes.retro.models.props import crt_terminal

    def glass_bezel(grid: VoxelGrid) -> int:  # interior of the screen glass, clear of the bezel rim
        return sum(1 for (x, y, z), k in grid.items() if k == "bezel" and y == -5 and -13 <= x <= 12 and 29 <= z <= 44)

    grid = _merged(_clean("broken_terminal"))
    assert glass_bezel(crt_terminal.build_clean()) == 0
    assert glass_bezel(grid) >= 20, "crack lines on the glass"
    used = grid.keys_used()
    assert "crt_green_dim" in used and "crt_green" not in used


# --- M3a Task 7: the rest of the derelict roster ---------------------------------------------


def test_cube_sentinel_drone_parts() -> None:
    from voxelkit.manifest import RIGS

    assert ASSETS["cube_sentinel"].footprint_cells == (1, 1) and "drone" in RIGS
    for spec in _specs_for("cube_sentinel"):
        parts = {p.name: p for p in spec.parts}
        assert set(parts) == {"body", "eye", "thruster_l", "thruster_r"}
        assert parts["body"].parent is None
        assert {n: parts[n].parent for n in ("eye", "thruster_l", "thruster_r")} == {n: "body" for n in ("eye", "thruster_l", "thruster_r")}
        lo, hi = parts["body"].grid.bounds()
        assert all(26 <= h - l + 1 <= 34 for l, h in zip(lo, hi)), "a cube of about 30 voxels"
        bases = {re.sub(r"_\d+$", "", k) for k in parts["body"].grid.keys_used()}
        assert {"dhull", "rust"} <= bases
        eye = parts["eye"].grid
        assert {"eye_red", "bezel"} <= eye.keys_used()
        assert eye.bounds()[1][1] < parts["body"].grid.bounds()[0][1], "the optic is on the -Y face"
        l_lo, _ = parts["thruster_l"].grid.bounds()
        _, r_hi = parts["thruster_r"].grid.bounds()
        assert l_lo[0] > 0 > r_hi[0]
        assert parts["thruster_l"].pivot[0] == -parts["thruster_r"].pivot[0] > 0
        assert abs(parts["thruster_l"].pivot[0]) <= parts["body"].grid.bounds()[1][0] + 1
        muzzle = next(m for m in spec.markers if m.name == "muzzle")
        assert muzzle.parent == "eye" and muzzle.position[1] <= eye.bounds()[0][1] + 1
        lo, hi = _merged(spec).bounds()
        assert lo[2] >= 0 and -32 <= lo[0] and hi[0] < 32 and -32 <= lo[1] and hi[1] < 32


def test_swarm_rig_registered() -> None:
    from voxelkit.manifest import RIGS, AssetInfo

    assert "swarm" in RIGS
    AssetInfo("x", "derelict", "enemies", rig="swarm")
    with pytest.raises(ValueError, match="bogus"):
        AssetInfo("x", "derelict", "enemies", rig="bogus")


def test_spark_mites_parts_and_radius() -> None:
    from themes.retro.models.enemies.spark_mites import CENTRE, RADIUS

    assert (CENTRE, RADIUS) == ((0, 0, 32), 16)
    for spec in _specs_for("spark_mites"):
        parts = {p.name: p for p in spec.parts}
        assert set(parts) == {f"mite_{i}" for i in range(8)}
        for part in parts.values():
            assert part.parent is None
            lo, hi = part.grid.bounds()
            assert tuple(h - l + 1 for l, h in zip(lo, hi)) == (4, 4, 4) and len(part.grid) == 64
            assert part.grid.keys_used() == {"mite_glow"}
            centre = [(l + h + 1) / 2 for l, h in zip(lo, hi)]
            assert sum((c - m) ** 2 for c, m in zip(centre, CENTRE)) <= RADIUS**2
            assert part.pivot == tuple(centre)
        light = next(m for m in spec.markers if m.name == "light_swarm")
        assert light.parent == "mite_0"
    info = ASSETS["spark_mites"]
    assert [(lt.marker, lt.color_hex, lt.intensity, lt.range_m) for lt in info.lights] == [
        ("light_swarm", PALETTE["mite_glow"].hex, 1.0, 2.0)
    ]
    assert sorted(s.name for s in _specs_for("spark_mites")) == ["spark_mites_clean", "spark_mites_worn"]


def test_brood_sizes_share_the_alien_rig() -> None:
    from themes.retro.templates.alien_body import ALIEN_PARTS

    for base_id, height in (("brood_small", 28), ("brood_medium", 64)):
        assert ASSETS[base_id].rig == "alien" and ASSETS[base_id].footprint_cells == (1, 1)
        for spec in _specs_for(base_id):
            parts = {p.name: p for p in spec.parts}
            assert set(parts) == set(ALIEN_PARTS)
            assert {n: p.parent for n, p in parts.items()} == ALIEN_PARENTS
            lo, hi = _merged(spec).bounds()
            assert lo[2] == 0 and abs(hi[2] + 1 - height) <= 2


def test_brood_small_has_no_muzzle() -> None:
    assert ASSETS["brood_small"].lights == ()
    for spec in _specs_for("brood_small"):
        assert "muzzle" not in {m.name for m in spec.markers}


def test_brood_medium_markers() -> None:
    info = ASSETS["brood_medium"]
    assert [(lt.marker, lt.color_hex, lt.intensity, lt.range_m) for lt in info.lights] == [
        ("light_sacs", PALETTE["sac_yellow"].hex, 0.8, 2.5)
    ]
    for spec in _specs_for("brood_medium"):
        markers = {m.name: m.parent for m in spec.markers}
        assert markers == {"muzzle": "head", "light_sacs": "sac"}


def test_brood_scythes_grow_with_the_size() -> None:
    def blade(base_id: str) -> int:
        lo, hi = {p.name: p for p in _clean(base_id).parts}["scythe_r"].grid.bounds()
        return max(h - l + 1 for l, h in zip(lo, hi))

    assert blade("brood_small") < blade("brood_medium") < blade("brood_mother")


def test_alien_markers_can_be_limited_and_reject_unknown_names() -> None:
    from themes.retro.templates.alien_body import alien_markers

    assert [m.name for m in alien_markers(64)] == ["muzzle", "light_sacs"]
    assert [m.name for m in alien_markers(64, ("light_sacs",))] == ["light_sacs"]
    assert alien_markers(28, ()) == ()
    with pytest.raises(ValueError, match="bogus"):
        alien_markers(64, ("bogus",))


# --- M3a Task 8: the three survivors -----------------------------------------------------

SURVIVOR_IDS = ("survivor_worker", "survivor_scientist", "survivor_pilot")
SURVIVOR_DOMES = {"survivor_worker": "dome_amber", "survivor_scientist": "dome_cyan", "survivor_pilot": "dome_green"}
SURVIVOR_SUITS = {"survivor_worker": "suit_yellow", "survivor_scientist": "suit_white", "survivor_pilot": "corp_teal"}


def _survivor_parts(survivor_id: str) -> dict[str, VoxelGrid]:
    import importlib

    return importlib.import_module(f"themes.retro.models.characters.{survivor_id}").build_parts()


def _all_keys(parts: dict[str, VoxelGrid]) -> set[str]:
    return set().union(*(g.keys_used() for g in parts.values()))


@pytest.mark.parametrize("survivor_id", SURVIVOR_IDS)
def test_survivor_infos(survivor_id: str) -> None:
    from voxelkit.manifest import LightSpec

    info = ASSETS[survivor_id]
    assert (info.act, info.category, info.rig) == ("derelict", "characters", "humanoid")
    assert info.lights == (LightSpec("light_lantern", "#ffc46b", 1.0, 3.0),)
    assert sorted(s.name for s in _specs_for(survivor_id)) == [f"{survivor_id}_clean", f"{survivor_id}_worn"]
    for spec in _specs_for(survivor_id):
        assert {m.name for m in spec.markers} >= {"hand_r", "hand_l", "light_lantern"}


@pytest.mark.parametrize("survivor_id", SURVIVOR_IDS)
def test_survivors_cracked_helmet(survivor_id: str) -> None:
    from themes.retro.templates.hd_body import DOME_RADIUS, _dome_distance

    head = _survivor_parts(survivor_id)["head"]
    dome = SURVIVOR_DOMES[survivor_id]
    assert {dome, "bezel"} <= head.keys_used()
    crack = [pos for pos, key in head.items() if key == "bezel" and DOME_RADIUS - 1.5 <= _dome_distance(*pos) <= DOME_RADIUS]
    xs = [x for x, _, _ in crack]
    assert len(crack) >= 12 and max(xs) - min(xs) >= 10, "a crack line runs across the dome surface"


@pytest.mark.parametrize("survivor_id", SURVIVOR_IDS)
def test_survivors_carry_lantern(survivor_id: str) -> None:
    parts = _survivor_parts(survivor_id)
    assert "dome_amber" in parts["forearm_l"].keys_used()
    assert "dome_amber" not in parts["forearm_r"].keys_used()
    for spec in _specs_for(survivor_id):
        marker = next(m for m in spec.markers if m.name == "light_lantern")
        assert marker.parent == "forearm_l"
        x, y, z = marker.position
        lantern = [pos for pos, key in parts["forearm_l"].items() if key == "dome_amber"]
        assert any(abs(x - (px + 0.5)) <= 1.5 and abs(y - (py + 0.5)) <= 1.5 and abs(z - (pz + 0.5)) <= 1.5 for px, py, pz in lantern)


@pytest.mark.parametrize("survivor_id", SURVIVOR_IDS)
def test_survivors_have_ragged_suits(survivor_id: str) -> None:
    body = _survivor_parts(survivor_id)
    torn = [k for k in ("torso", "pelvis", "arm_r", "leg_r", "shin_r", "arm_l", "leg_l", "shin_l") if "suit_dark" in body[k].keys_used()]
    assert len(torn) >= 3, f"torn patches show suit_dark on several parts, got {torn}"
    assert SURVIVOR_SUITS[survivor_id] in body["torso"].keys_used()


def test_survivor_outfits_differ() -> None:
    suits = {sid: SURVIVOR_SUITS[sid] in _all_keys(_survivor_parts(sid)) for sid in SURVIVOR_IDS}
    assert all(suits.values())
    for a in SURVIVOR_IDS:
        for b in SURVIVOR_IDS:
            if a != b:
                assert SURVIVOR_SUITS[b] not in _survivor_parts(a)["torso"].keys_used(), (a, b)
    worker, scientist, pilot = (_survivor_parts(sid) for sid in SURVIVOR_IDS)
    assert "rust_dark" in worker["pelvis"].keys_used() or "hull_dark" in worker["pelvis"].keys_used(), "tool belt"
    assert min(z for (_, _, z), k in scientist["leg_r"].items() if k == "suit_white") <= 16, "coat to the knees"
    assert min(z for (_, _, z), k in scientist["leg_r"].items() if k == "suit_white") < min(
        z for (_, _, z), k in worker["leg_r"].items() if k == "suit_yellow"
    ) or "suit_dark" in scientist["shin_r"].keys_used()
    assert {"steel", "bezel"} <= pilot["head"].keys_used(), "headset on the helmet rim"
    headset = [pos for pos, k in pilot["head"].items() if k == "bezel" and abs(pos[0]) >= 9]
    assert headset, "ear cups sit outside the dome"


def test_survivor_tear_rejects_empty_patch() -> None:
    from themes.retro.templates.survivor_gear import tear_suit

    body = {"torso": VoxelGrid()}
    body["torso"].fill_box((0, 0, 0), (3, 3, 3), "suit_white")
    with pytest.raises(ValueError, match="probe"):
        tear_suit("probe", body, (("torso", (10, 10, 10), (12, 12, 12)),))
    tear_suit("probe", body, (("torso", (0, 0, 0), (1, 1, 1)),))
    assert body["torso"].get((0, 0, 0)) == "suit_dark" and body["torso"].get((3, 3, 3)) == "suit_white"


def test_survivor_crack_rejects_missing_dome() -> None:
    from themes.retro.templates.survivor_gear import crack_dome

    head = VoxelGrid()
    head.fill_box((-5, -5, 52), (4, 4, 63), "skin_mid")
    with pytest.raises(ValueError, match="probe"):
        crack_dome("probe", head, "dome_cyan")
