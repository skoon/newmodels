"""Retro model registry: module tuples per category and AssetInfo lookup by spec name."""

from types import ModuleType

from themes.retro.models.characters import (
    dock_worker,
    engineer,
    medic,
    quartermaster,
    soldier,
    station_doctor,
    survivor_pilot,
    survivor_scientist,
    survivor_worker,
)
from themes.retro.models.enemies import (
    brood_medium,
    brood_mother,
    brood_small,
    cube_sentinel,
    grappler,
    mini_drone,
    robot_vacuum,
    rust_walker,
    security_bot,
    spark_mites,
    spider_drone,
    wall_turret,
)
from themes.retro.models.items import (
    armor_plate,
    data_tape,
    deploy_turret,
    emp_mine,
    frag_grenade,
    keycard,
    medkit,
    repair_drone,
    scrap_pile,
    stim_injector,
    toxin_dart,
)
from themes.retro.models.props import (
    bot_carcass,
    broken_terminal,
    bunk,
    cable_tray,
    cargo_crane,
    cockpit_console,
    collapsed_bulkhead,
    control_panel,
    crate_large,
    crate_small,
    crate_stack,
    crt_terminal,
    cryo_pod,
    debris_pile,
    floor_vent,
    gas_canisters,
    growth_floor,
    growth_mass,
    hazard_barrier,
    junction_box_sparking,
    locker,
    med_station,
    overgrown_console,
    pipe_run_corner,
    pipe_run_straight,
    robot_arm,
    sensor_holo_pedestal,
    sensor_radar_console,
    sensor_spectrum_rack,
    server_rack,
    shelf_archive,
    shelf_office_wall,
    shelf_utility,
    sparking_cable_wall,
    torn_grate,
    vending_machine,
    workstation_compact,
    workstation_desk,
    workstation_engineering,
    office_chair_pod,
    office_chair_swivel,
    office_chair_task,
    office_credenza,
    office_divider_screen,
    office_lamp_floor,
    office_planter_pod,
    office_sofa_curved,
    office_table_coffee,
    office_table_conference,
)
from themes.retro.models.tiles import (
    derelict_door_airlock,
    derelict_door_blast,
    derelict_floor_grate,
    derelict_floor_plate,
    derelict_pillar,
    derelict_stairs,
    derelict_wall_corner,
    derelict_wall_cross,
    derelict_wall_end,
    derelict_wall_post,
    derelict_wall_t,
    derelict_wall_straight,
    door_airlock,
    door_blast,
    floor_grate,
    floor_grate_holed,
    floor_hazard_edge,
    floor_plate,
    pillar,
    stairs,
    wall_breached,
    wall_cables_torn,
    wall_corner,
    wall_cross,
    wall_end,
    wall_post,
    wall_sparking,
    wall_straight,
    wall_straight_cables,
    wall_t,
)
from themes.retro.models.weapons import arc_thrower, plasma_rifle, rivet_pistol, scatter_cannon
from voxelkit.manifest import AssetInfo

TILES: tuple[ModuleType, ...] = (
    floor_plate,
    floor_grate,
    floor_hazard_edge,
    wall_straight,
    wall_post,
    wall_end,
    wall_corner,
    wall_t,
    wall_cross,
    wall_straight_cables,
    door_blast,
    door_airlock,
    stairs,
    pillar,
    derelict_wall_straight,
    wall_breached,
    floor_grate_holed,
    derelict_door_airlock,
    derelict_door_blast,
    derelict_floor_grate,
    derelict_floor_plate,
    derelict_pillar,
    derelict_stairs,
    derelict_wall_corner,
    derelict_wall_cross,
    derelict_wall_end,
    derelict_wall_post,
    derelict_wall_t,
    wall_cables_torn,
    wall_sparking,
)
PROPS: tuple[ModuleType, ...] = (
    crt_terminal,
    crate_small,
    crate_large,
    crate_stack,
    server_rack,
    control_panel,
    gas_canisters,
    pipe_run_straight,
    pipe_run_corner,
    cable_tray,
    floor_vent,
    robot_arm,
    cargo_crane,
    vending_machine,
    bunk,
    locker,
    med_station,
    cryo_pod,
    hazard_barrier,
    workstation_desk,
    workstation_engineering,
    workstation_compact,
    shelf_utility,
    shelf_office_wall,
    shelf_archive,
    sensor_radar_console,
    sensor_spectrum_rack,
    sensor_holo_pedestal,
    office_sofa_curved,
    office_chair_pod,
    office_chair_swivel,
    office_chair_task,
    office_table_coffee,
    office_table_conference,
    office_credenza,
    office_lamp_floor,
    office_planter_pod,
    office_divider_screen,
    overgrown_console,
    broken_terminal,
    sparking_cable_wall,
    collapsed_bulkhead,
    torn_grate,
    debris_pile,
    bot_carcass,
    junction_box_sparking,
    growth_floor,
    growth_mass,
    cockpit_console,
)
CHARACTERS: tuple[ModuleType, ...] = (
    soldier,
    engineer,
    medic,
    quartermaster,
    dock_worker,
    station_doctor,
    survivor_worker,
    survivor_scientist,
    survivor_pilot,
)
ENEMIES: tuple[ModuleType, ...] = (
    spider_drone,
    security_bot,
    wall_turret,
    grappler,
    mini_drone,
    robot_vacuum,
    brood_mother,
    rust_walker,
    cube_sentinel,
    spark_mites,
    brood_small,
    brood_medium,
)
WEAPONS: tuple[ModuleType, ...] = (rivet_pistol, plasma_rifle, arc_thrower, scatter_cannon)
ITEMS: tuple[ModuleType, ...] = (
    medkit,
    stim_injector,
    keycard,
    scrap_pile,
    frag_grenade,
    deploy_turret,
    repair_drone,
    emp_mine,
    toxin_dart,
    armor_plate,
    data_tape,
)

ALL_MODULES: tuple[ModuleType, ...] = (*TILES, *PROPS, *CHARACTERS, *ENEMIES, *WEAPONS, *ITEMS)


def _collect(modules: tuple[ModuleType, ...]) -> dict[str, AssetInfo]:
    assets: dict[str, AssetInfo] = {}
    for module in modules:
        infos = getattr(module, "INFOS", None) or (module.INFO,)
        for info in infos:
            if info.id in assets:
                raise ValueError(f"duplicate retro asset id {info.id!r} in {module.__name__}")
            assets[info.id] = info
    return assets


ASSETS: dict[str, AssetInfo] = _collect(ALL_MODULES)


def info_for(spec_name: str) -> AssetInfo:
    """Return the AssetInfo whose id is the longest ``_``-delimited prefix of ``spec_name``."""
    matches = [
        base_id
        for base_id in ASSETS
        if spec_name == base_id or spec_name.startswith(f"{base_id}_")
    ]
    if not matches:
        raise KeyError(f"no retro asset matches spec {spec_name!r}")
    return ASSETS[max(matches, key=len)]
