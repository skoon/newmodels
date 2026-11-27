"""Retro model registry: module tuples per category and AssetInfo lookup by spec name."""

from types import ModuleType

from themes.retro.models.characters import engineer, medic, soldier
from themes.retro.models.enemies import security_bot, spider_drone, wall_turret
from themes.retro.models.items import (
    armor_plate,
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
    cable_tray,
    control_panel,
    crate_large,
    crate_small,
    crate_stack,
    crt_terminal,
    floor_vent,
    gas_canisters,
    pipe_run_corner,
    pipe_run_straight,
    server_rack,
)
from themes.retro.models.tiles import (
    door_airlock,
    door_blast,
    floor_grate,
    floor_hazard_edge,
    floor_plate,
    pillar,
    stairs,
    wall_corner,
    wall_cross,
    wall_end,
    wall_post,
    wall_straight,
    wall_straight_cables,
    wall_t,
)
from themes.retro.models.weapons import arc_thrower, plasma_rifle, rivet_pistol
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
)
CHARACTERS: tuple[ModuleType, ...] = (soldier, engineer, medic)
ENEMIES: tuple[ModuleType, ...] = (spider_drone, security_bot, wall_turret)
WEAPONS: tuple[ModuleType, ...] = (rivet_pistol, plasma_rifle, arc_thrower)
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
